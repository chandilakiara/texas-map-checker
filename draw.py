import glob, random
import geopandas as gpd
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DISTRICTS = 38
TOLERANCE = 0.01   # districts can be 1% above or below equal size
TRIES = 20         # number of maps to draw; the best one is kept

# Load the data and join population to the shapes
shapes = gpd.read_file(glob.glob("data/**/*.shp", recursive=True)[0])
pop = pd.read_csv(glob.glob("data/**/*Pop*.txt", recursive=True)[0], sep=None, engine="python")
shapes["key"] = shapes["VTDKEY"].astype(int)
pop["key"] = pop["VTDKEY"].astype(int)
data = shapes.merge(pop[["key", "total"]], on="key", how="left").reset_index(drop=True)
data["total"] = data["total"].fillna(0)
print("People counted:", int(data["total"].sum()))

# Find which precincts touch each other
near = data[["geometry"]].copy()
near["geometry"] = near.geometry.buffer(10)
pairs = gpd.sjoin(near, data[["geometry"]], predicate="intersects")
G = nx.Graph()
G.add_nodes_from(data.index)
G.add_edges_from((a, b) for a, b in zip(pairs.index, pairs["index_right"]) if a < b)

# Connect any islands to their closest neighbor
points = data.geometry.representative_point()
while not nx.is_connected(G):
    island = min(nx.connected_components(G), key=len)
    others = points.drop(list(island))
    _, a, b = min((others.distance(points[i]).min(), i, others.distance(points[i]).idxmin()) for i in island)
    G.add_edge(a, b)

county = data["CNTY"].to_dict()
people = data["total"].to_dict()
ideal = sum(people.values()) / DISTRICTS
low, high = ideal * (1 - TOLERANCE), ideal * (1 + TOLERANCE)

def cut_one(nodes, left):
    """Cut one district off the remaining area, avoiding county splits."""
    sub = G.subgraph(nodes)
    for a, b in sub.edges():
        sub[a][b]["w"] = random.random() + (county[a] != county[b])
    tree = nx.minimum_spanning_tree(sub, weight="w")
    root = random.choice(list(nodes))
    parent = dict(nx.bfs_predecessors(tree, root))
    order = [root] + [child for _, child in nx.bfs_edges(tree, root)]
    size = {n: people[n] for n in order}
    for n in reversed(order[1:]):
        size[parent[n]] += size[n]
    total = size[root]
    good = []
    for n in order[1:]:
        for below in (True, False):
            district = size[n] if below else total - size[n]
            rest = total - district
            if low <= district <= high and (left - 1) * low <= rest <= (left - 1) * high:
                good.append((county[n] == county[parent[n]], random.random(), n, below))
    if not good:
        return None
    _, _, n, below = min(good)
    tree.remove_edge(n, parent[n])
    return nx.node_connected_component(tree, n if below else parent[n])

def draw_map():
    remaining, plan = set(G.nodes), {}
    for number in range(1, DISTRICTS):
        for _ in range(200):
            piece = cut_one(remaining, DISTRICTS - number + 1)
            if piece:
                break
        else:
            return None
        plan.update({n: number for n in piece})
        remaining -= piece
    plan.update({n: DISTRICTS for n in remaining})
    return plan

def split_counties(plan):
    table = pd.DataFrame({"c": pd.Series(county), "d": pd.Series(plan)})
    return int((table.groupby("c")["d"].nunique() > 1).sum())

best, best_score = None, 10**9
for i in range(TRIES):
    random.seed(i)
    plan = draw_map()
    if plan is None:
        print(f"Map {i + 1}: got stuck, skipping")
        continue
    score = split_counties(plan)
    print(f"Map {i + 1}: splits {score} counties")
    if score < best_score:
        best, best_score = plan, score

if best is None:
    raise SystemExit("No map worked. Try a bigger TOLERANCE.")

data["district"] = data.index.map(best)
data[["key", "district"]].to_csv("suggested_map.csv", index=False)
data.plot(column="district", cmap="tab20", figsize=(10, 10))
plt.axis("off")
plt.title(f"Draft suggested map: {best_score} counties split")
plt.savefig("suggested_map.png", dpi=150, bbox_inches="tight")
print("Done! Open suggested_map.png")
