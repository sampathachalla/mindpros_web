import json,struct,sys,pathlib
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.glb")):
    b=f.read_bytes(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n])
    print("==",f.name,len(b)//1024,"KB","images",len(j.get("images",[])))
    for x in j["nodes"]:
        if "mesh" in x:
            for p in j["meshes"][x["mesh"]]["primitives"]:
                a=j["accessors"][p["attributes"]["POSITION"]]
                print(x["name"],j["materials"][p["material"]]["name"] if "material" in p else None,[k for k in p["attributes"] if k not in("POSITION","NORMAL")],[round(v,2) for v in a["min"]],[round(v,2) for v in a["max"]],x.get("translation",""))
