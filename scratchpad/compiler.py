import sys
import argparse
import json
import zipfile
from pathlib import Path
import random
import string

full_template_structure = {
  "targets": [
    {
      "isStage": True,
      "name": "Stage",
      "variables": {},
      "lists": {},
      "broadcasts": {},
      "blocks": {},
      "comments": {},
      "currentCostume": 0,
      "costumes": [
        {
          "name": "backdrop1",
          "dataFormat": "svg",
          "assetId": "cd21514d0531fdffb22204e0ec5ed84a",
          "md5ext": "cd21514d0531fdffb22204e0ec5ed84a.svg",
          "rotationCenterX": 240,
          "rotationCenterY": 180
        }
      ],
      "sounds": [],
      "volume": 100,
      "layerOrder": 0,
      "tempo": 60,
      "videoTransparency": 50,
      "videoState": "on",
      "textToSpeechLanguage": None
    },
    {
      "isStage": False,
      "name": "Sprite1",
      "variables": {},
      "lists": {},
      "broadcasts": {},
      "blocks": {},
      "comments": {},
      "currentCostume": 0,
      "costumes": [
        {
          "name": "costume1",
          "bitmapResolution": 1,
          "dataFormat": "svg",
          "assetId": "14e46ec3e2ba471c2adfe8f119052307",
          "md5ext": "14e46ec3e2ba471c2adfe8f119052307.svg",
          "rotationCenterX": 0,
          "rotationCenterY": 0
        }
      ],
      "sounds": [],
      "volume": 100,
      "layerOrder": 1,
      "visible": True,
      "x": 0,
      "y": 0,
      "size": 100,
      "direction": 90,
      "draggable": False,
      "rotationStyle": "all around"
    }
  ],
  "monitors": [
    {
      "id": "^Z,s_7kI@eD1bJk:AU^Q",
      "mode": "default",
      "opcode": "data_variable",
      "params": {
        "VARIABLE": "smth"
      },
      "spriteName": "Sprite1",
      "value": 0,
      "width": 0,
      "height": 0,
      "x": 5,
      "y": 5,
      "visible": False,
      "sliderMin": 0,
      "sliderMax": 100,
      "isDiscrete": True
    }
  ],
  "extensions": ["pen"],
  "meta": {
    "semver": "3.0.0",
    "vm": "13.7.1",
    "agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36"
  }
}

def gen_scratch_id():
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
    return ''.join(random.choices(chars, k=20))

def val_type_anilizer(value:str):
    if value[0] == '"':
        return (10, value[1:-1])
    elif value[0] == '#':
        return (9, value.lower())
    elif value.lower() in ["true", "false"]:
        return (7, value.lower())
    else:
        return (4, str(value))
    
def is_val_or_num(val_table:dict, info):
    if info in val_table.keys():
        return val_table[info][0]
    else:
        return val_type_anilizer(info)

def parser_ig(source):
    start_block = {
        "opcode": "event_whenflagclicked",
          "next": "Z%c{f:7gf16gEgk73g|D",
          "parent": "null",
          "inputs": {},
          "fields": {},
          "shadow": False,
          "topLevel": True,
          "x": 340,
          "y": 180
    }
    val_table = {}
    instructions = [["Cm4?F(imiU2]eGS!;_bv", start_block]]
    lines = source.splitlines()
    for i in lines:
        i = str(i)
        cmd = i.split(" ")[0]
        params = i.split(" ")[1:]

        parent = "null"
        self_uuid = gen_scratch_id()
        if instructions: parent = instructions[-1][0]
        if parent == "null": self_uuid = "Cm4?F(imiU2]eGS!;_bv"

        struction = None
        val_state = False

        if cmd == "val":
            uuid = gen_scratch_id()
            val_table[params[0]] = (val_type_anilizer(params[1]), uuid)
            val_state = True
        
        elif cmd == "print":
            struction = {
                "opcode": "looks_say",
                "next": "null",
                "parent": parent,
                "inputs": {
                    "MESSAGE": [
                      1,
                      [
                        is_val_or_num(val_table, params[0])[0],
                        is_val_or_num(val_table, params[0])[1]
                      ]
                    ]
                },
                "fields": {},
                "shadow": False,
                "topLevel": False,
                "x": 340,
                "y": 180
            }

        elif cmd == "size":
            struction = {
                "opcode": "pen_setPenSizeTo",
                "next": "null",
                "parent": parent,
                "inputs": {
                    "SIZE": [
                        1,
                        [
                            is_val_or_num(val_table, params[0])[0],
                            is_val_or_num(val_table, params[0])[1]
                        ]
                    ]
                },
                "fields": {},
                "shadow": False,
                "topLevel": False,
            }
        
        elif cmd in ["srt_draw", "end_draw"]:
            opcode = "pen_penDOWN"
            if cmd == "end_draw":
                opcode = "pen_penUp"
            struction = {
                "opcode": opcode,
                "next": "null",
                "parent": parent,
                "inputs": {},
                "fields": {},
                "shadow": False,
                "topLevel": False,
            }

        elif cmd == "goto":
            struction = {
                "opcode": "motion_gotoxy",
                "next": "null",
                "parent": parent,
                "inputs": {
                    "X": [
                      1,
                      [
                        is_val_or_num(val_table, params[0])[0],
                        is_val_or_num(val_table, params[0])[1]
                      ]
                    ],
                    "Y": [
                      1,
                      [
                        is_val_or_num(val_table, params[1])[0],
                        is_val_or_num(val_table, params[1])[1]
                      ]
                    ]
                },
                "fields": {},
                "shadow": False,
                "topLevel": False,
            }

        elif cmd == "draw_col":
            struction = {
                "opcode": "pen_setPenColorToColor",
                "next": "null",
                "parent": parent,
                "inputs": {
                    "COLOR": [
                          1,
                          [
                            is_val_or_num(val_table, params[0])[0],
                            is_val_or_num(val_table, params[0])[1]
                        ]
                    ]
                },
                "fields": {},
                "shadow": False,
                "topLevel": False,
            }

        print(instructions)
        if not val_state:
            instructions[-1][1]["next"] = self_uuid
            instructions.append((self_uuid, struction))

    return instructions, val_table

def compile_list(source):
    data = parser_ig(source)
    instructions = data[0]
    val_table= data[1]
    project = {}
    vals = {}
    for i in instructions:
        uuid = i[0]
        structure = i[1]
        project[uuid] = structure

    for i in val_table.keys():
        name = i
        uuid = val_table[i][1]
        value = val_table[i][0][1]
        vals[uuid] = [name, value]

    copy_templete = full_template_structure.copy()

    copy_templete["targets"][1]["blocks"] = project
    copy_templete["targets"][1]["variables"] = vals

    return copy_templete

def main():
    parser = argparse.ArgumentParser(description="ScratchPad Compiler")
    parser.add_argument("input", help="Input .ss file")
    parser.add_argument("-o", "--output", default="output.sb3", help="Output .sb3 file")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of sb3")
    
    args = parser.parse_args()
    
    # Read source
    source = Path(args.input).read_text()
    
    # YOU IMPLEMENT THIS: return Scratch JSON dict
    project = compile_list(source)
    json.dump(project, sys.stdout, indent=2)
    
    # Output
    if args.json:
        json.dump(project, sys.stdout, indent=2)
    else:
        with zipfile.ZipFile("output.sb3", "w") as zf:
            zf.writestr("project.json", json.dumps(project))
            # Add assets
            zf.write("assets/cd21514d0531fdffb22204e0ec5ed84a.svg", "cd21514d0531fdffb22204e0ec5ed84a.svg")
            zf.write("assets/14e46ec3e2ba471c2adfe8f119052307.svg", "14e46ec3e2ba471c2adfe8f119052307.svg")
        print(f"✅ {args.output}")

if __name__ == "__main__":
    main()