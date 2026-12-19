"""Read the record the earlier writer left with the unchanged Simplex module."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import project


def run(source, state):
    facts=project.observations(source,state)
    return project.derive(state,facts,{},[])


if __name__=="__main__":
    data=json.loads(Path("editor/record/project.json").read_text())
    for name,folder,output in [("old","editor","prior-view.json"),("new","later/Peak","later/Peak/reading.json")]:
        result=run(Path(folder),data)
        print(name,len(result['facts']),[(row["id"],row["kind"],row['stale']) for row in result["rows"]])
        Path(output).write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
