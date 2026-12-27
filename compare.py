import glob, zipfile
import geopandas as gpd
import pandas as pd

# 2024 presidential votes in each precinct
z = zipfile.ZipFile("2024-general-vtds-election-data.zip")
votes = pd.read_csv(z.open("2024_General_Election_Returns.csv"), low_memory=False)
votes = votes[(votes["Office"] == "President") & votes["Party"].isin(["D", "R"])]
votes = votes.pivot_table(index="vtdkeyvalue", columns="Party", values="Votes", aggfunc="sum")
print("Statewide votes:", votes.sum().to_dict())

# Precinct shapes
vtds = gpd.read_file(glob.glob("data/**/*.shp", recursive=True)[0])
vtds["key"] = vtds["VTDKEY"].astype(int)

# Current map: find which district each precinct sits in
zipfile.ZipFile("planc2333.zip").extractall("plan")
plan = gpd.read_file(glob.glob("plan/**/*.shp", recursive=True)[0]).to_crs(vtds.crs)
column = [c for c in plan.columns if c.lower() == "district"][0]
points = vtds[["key"]].set_geometry(vtds.geometry.representative_point())
joined = gpd.sjoin(points, plan[[column, "geometry"]], predicate="within")
current = joined.set_index("key")[column]

# Your suggested map
suggested = pd.read_csv("suggested_map.csv").set_index("key")["district"]

results = []
for name, districts in [("Current map", current), ("Suggested map", suggested)]:
    table = votes.join(districts.rename("district"), how="inner").groupby("district")[["D", "R"]].sum()
    dem = int((table["D"] > table["R"]).sum())
    rep = int((table["R"] > table["D"]).sum())
    print(name, "- districts:", len(table), "Democratic:", dem, "Republican:", rep)
    results.append({"Map": name, "Democratic": dem, "Republican": rep})

pd.DataFrame(results).to_csv("results.csv", index=False)