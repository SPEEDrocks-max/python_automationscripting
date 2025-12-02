import os
import json
import sys
import shutil
from subprocess import PIPE , run 

GAME_PATH_DIR = "game"
GAME_CODE_EXTENSION = ".go"
GAME_COMPLILE_COMMAND = ["go", "build"]

def find_all_game_paths(source):
     game_paths = []
  
     for root , dirs , files in os.walk(source):
         for directory in dirs:
             if GAME_PATH_DIR in directory.lower():
                 path = os.path.join(source , directory)
                 game_paths.append(path)
                 
              
         break

     return game_paths

def copy_and_overwrite(source , dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(source , dest)         

def get_name_paths(paths, to_strip):
    name_paths = []
    for path in paths:
         _, dir_name = os.path.split(path)
         new_dir_name = dir_name.replace(to_strip , "")
         name_paths.append(new_dir_name)
    return name_paths
        

def create_dir(path):
    if not os.path.exists(path):
        os.mkdir(path)

def json_metadata(path , game_dirs):
    data = {
        "games" : game_dirs ,
        "No_of_games" : len(game_dirs)
    }

    with open(path , "w") as f:
        json.dump(data , f)

def compile_game_code(path):
    code_file_name = None
    for root , dirs , files in os.walk(path):
        for file in files:
            if file.endswith(GAME_CODE_EXTENSION):
                code_file_name = file
                break
        break   

    if code_file_name is None:
        return
    
    command = GAME_COMPLILE_COMMAND + [code_file_name]
    run_command(command , path)

def run_command(command , path):
    cwd = os.getcwd()
    os.chdir(path)

    try:
        process = run(command , stdout = PIPE , stdin = PIPE , universal_newlines= True, shell=True)
        print("Compile result" , process)
    except Exception as e:
        print(f"Compilation failed: {e}")
    finally:
        os.chdir(cwd)


def main(source , target) :
   cwd = os.getcwd()
   current_path = os.path.join(cwd , source)
   target_path = os.path.join(cwd , target)
   
   game_paths = find_all_game_paths(current_path)
   
   new_game_dirs = get_name_paths(game_paths , "_game")
   json_path = os.path.join(target_path , "metadata.json")
   json_metadata(json_path , new_game_dirs)

   create_dir(target_path)
     
   for src , dest in zip(game_paths , new_game_dirs):
       dest_path = os.path.join(target_path , dest)
       copy_and_overwrite(src , dest_path)
       compile_game_code(dest_path)
  

if __name__ == "__main__":
    args = sys.argv
    if len(args) != 3 :
      raise Exception("you must pass a source and destination folder as arguments")


    source , target = args[1:] 
    main(source , target)