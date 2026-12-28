from pathlib import Path
import shutil
import string
from datetime import datetime

#folder for anything that needs checking by hand
QUARANTINE = "Manual-Review"

#--try optimize (14/08/26)
#Get Target Directory
#-prompt using input wraped in pathlib
#-verify directory exists before proceeding
def dir_finder():
    found = False
    while not found:
        #define fl_dir as a path
        fl_dir = Path(input("Input desired directory: "))
        if fl_dir == Path(""):
            print("Error: Invalid directory path")
            continue
        if (fl_dir).is_dir() == True:
            print ("Directory Found!")
            confirm = input (F'Are you sure {fl_dir} is the right directory? (Y/N)')
            #F string lets you add vars in input, works even tho green
            if confirm and confirm[0].lower() == "y":
                found = True
                print ("Directory Confirmed!")
            else:
                found = False
        else:
            print ("Error: Unable to find Directory")
    return fl_dir

#Scan for FLPs
#-go over flp files in every subfolder 
def dir_scan(fl_dir):
    print("---Unorganized .flp files found--")
    dir_list = list(fl_dir.glob("*.flp"))
    for flp_file in fl_dir.glob("*.flp"):
        #.name gives name+ file type, .stem gives name wihtout file type
        if not flp_file.parent.name == flp_file.stem:
            continue
        print(flp_file.name)
    dir_size = len(dir_list) 
    print(f"{dir_size} Files Found")

#Move without overwriting
#-if the name is free in target folder, move it there
#-if taken, move to quarantine, never rename or replace
def safe_move(file, target_folder, fl_dir):
    quarantine = fl_dir / QUARANTINE
    if not (target_folder/file.name).exists():
        print(f"Moving {file.name} to {target_folder}")
        shutil.move(file, target_folder/file.name)
    elif not (quarantine/file.name).exists():
        print(f"{file.name} alr exists in {target_folder.name}, moving to quarantine")
        quarantine.mkdir(exist_ok = True)
        shutil.move(file, quarantine/file.name)
    else:
        #taken in both places so don't touch it
        print(f"{file.name} alr in quarantine too, left where it is")

#Clean name for comparing only, real file name never changes
#-swap punctuation for spaces so Face!!!! and Face! both become Face
#-keep # because F and F# are different keys
def clean_name(stem):
    cleaned = ""
    for char in stem:
        if char in string.punctuation and char != "#":
            cleaned += " "
        else:
            cleaned += char
    #split + join gets rid of extra spaces
    cleaned = " ".join(cleaned.split())
    #if name was only punctuation (e.g. !!!) use original
    if cleaned == "":
        return stem
    return cleaned

"""#Create and Move Project
#-for each file.flp check if directory matching file.stem exists
def mk_dir(fl_dir):
    for flp_file in list(fl_dir.glob("*.flp")):
        target_folder = fl_dir / flp_file.stem
        if not target_folder.is_dir():
            #- if not create using mkdir and move flp inside
            print(f"{flp_file.stem} Folder not found, Creating missing folder")
            target_folder.mkdir(exist_ok = True) # double check folder doesn't exist b4 making it
            try:
                safe_move(flp_file, target_folder, fl_dir)
            except OSError as e:
                print(f"Error occurred while moving {flp_file.name}: {e}")
        else:
            print(f"{flp_file.stem} Folder alr exists")
            safe_move(flp_file, target_folder, fl_dir)

#Move exported audio
#-look for mp3 or wav in root folder, move matching exports into new project folder
#-exact name wins, if none then compare without punctuation
def file_move(fl_dir):
    file_types = (".mp3", ".wav")
    quarantine = fl_dir / QUARANTINE
    for ext in file_types:
        for audio_file in list(fl_dir.glob(f"*{ext}")):
            #sets so 2 flps in the same folder only count once
            exact = set()
            close = set()
            for flp_file in fl_dir.glob("*/*.flp"):
                #quarantine isn't a project
                if flp_file.parent.name == QUARANTINE:
                    continue
                if audio_file.stem == flp_file.stem:
                    exact.add(flp_file.parent)
                elif clean_name(audio_file.stem) == clean_name(flp_file.stem):
                    close.add(flp_file.parent)
            #if exact is empty use close
            matching = exact or close
            if len(matching) == 1:
                try:
                    safe_move(audio_file, matching.pop(), fl_dir)
                except OSError as e:
                    print(f"Error occurred while moving {audio_file.name}: {e}")
            elif len(matching) > 1:
                #0 = no project, 2+ = can't tell which one
                print(f"{audio_file.name} matched {len(matching)} projects, moving to quarantine")
                quarantine.mkdir(exist_ok = True)
                try:
                    safe_move(audio_file, quarantine, fl_dir)
                except OSError as e:
                    print(f"Error occurred while moving {audio_file.name}: {e}")
            else: 
                print(f"{audio_file.name} didn't match any projects, left in root folder")


"""


#FLP folder draft
#decides where flp goes no moves

def draft_flps(fl_dir):
    #make a list of (file, destination) pairs
    plan = []
    for flp_file in fl_dir.glob("*.flp"):
        target = fl_dir/flp_file.stem/flp_file.name #folder named after flp then file name
        if target.exists():
            target = fl_dir/QUARANTINE/flp_file.name
            if target.exists():
                print(f"{flp_file.name} already exists in {fl_dir/QUARANTINE}, left in root folder")
                continue
        plan.append((flp_file, target))
    return plan

#Plan audio moves
#-decides where each mp3 and wav goes, touches nothing
#-adds to the flp plan so 1 list holds every move
def draft_audio(fl_dir, plan):
    file_types = (".mp3", ".wav")
    #make a list of every project as (name, folder) pairs
    projects = []
    #projects that alr have a folder, only counts if folder name matches flp name
    for flp_file in fl_dir.glob("*/*.flp"):
        if flp_file.parent.name == flp_file.stem:
            projects.append((flp_file.stem, flp_file.parent))
    #projects that will get a folder from the flp plan
    for flp_file, target in plan:
        if target.parent.name != QUARANTINE:
            projects.append((target.stem, target.parent))

    for ext in file_types:
        for audio_file in fl_dir.glob(f"*{ext}"):
            #exact name wins, if none then compare without punctuation
            exact = set()
            close = set()
            for name, folder in projects:
                if audio_file.stem == name:
                    exact.add(folder)
                elif clean_name(audio_file.stem) == clean_name(name):
                    close.add(folder)
            #if exact is empty use close
            matching = exact or close
            if len(matching) == 0:
                print(f"{audio_file.name} didn't match any projects, left in root folder")
                continue
            quarantine_target = fl_dir/QUARANTINE/audio_file.name
            if len(matching) == 1:
                target = matching.pop()/audio_file.name
                if target.exists():
                    target = quarantine_target
            else:
                #2+ = can't tell which project
                target = quarantine_target
            if target.exists():
                print(f"{audio_file.name} already exists in {fl_dir/QUARANTINE}, left in root folder")
                continue
            plan.append((audio_file, target))
    return plan

def show_draft(plan): ##for each folder in plan, print its name then files going into it, indented
    folders = {}
    for file, target in plan:
        name = target.parent.name
        if name not in folders:
            folders[name] = [] #add first file in folder
        folders[name].append(file.name)
    for name, files in folders.items():
        print(f"{name}/")
        for file in files:
            print(f"  {file}")
    confirm = input("Proceed with these moves? (Y/N) ")
    if confirm and confirm[0].lower() == "y":
        return True
    else:
        print(f"Cancelled, no files were moved")
        return False


#Copy Related audio removed for now, could be useful later
"""
def copy_audio(fl_dir): # what would i need to feed into this?
#defire path for unsorted quarantine
    quarantine = Path(fl_dir/QUARANTINE)
    file_types = (".mp3", ".wav")
#loop through recoridngs + get st_mtime modification time of recordings
#fl_dir.glob("*/*.flp") as it's directly 1 folder in
    for ext in file_types:
        for audio_file in list(fl_dir.glob(f"*{ext}")):
        #modification time windows st_cttime is creation time
            created = datetime.fromtimestamp(audio_file.stat().st_ctime).date()
            matching = []
        #loop through flp files + get st_mtime of flp files
            for flps in fl_dir.glob("*/*.flp"):
                #quarantine isn't a project
                if flps.parent.name == QUARANTINE:
                    continue
                edited = datetime.fromtimestamp(flps.stat().st_mtime).date()
                if created == edited:
                    matching.append(flps)
            if len(matching) == 1:
                #copy audio to flp folder
                audio_folder = matching[0].parent / "Audio"
                audio_folder.mkdir(exist_ok = True)
                target = audio_folder / audio_file.name
                if not target.exists():
                    print(f"Copying {audio_file.name} to {audio_folder}")
                    shutil.copy2(audio_file, target)
                    audio_file.unlink() #delete original after copy
                else:
                    print(f"{audio_file.name} already exists in {audio_folder}, moving to quarantine")
                    quarantine.mkdir(exist_ok = True)
                    safe_move(audio_file, quarantine, fl_dir)
            else:
                #move to quarantine
                print(f"{audio_file.name} matched {len(matching)} projects by date, moving to quarantine")
                quarantine.mkdir(exist_ok = True)
                safe_move(audio_file, quarantine, fl_dir)
"""

def do_moves(plan):
    moved = 0 
    for file, target in plan:
        try:
            #make folder before move
            target.parent.mkdir(exist_ok = True)
            if target.parent.exists():
                print(f"{file.name} already exists in {target.parent}, skipping move")
                continue
            shutil.move(file, target)
            moved += 1
        except OSError as e:
            print(f"Error occurred while moving {file.name}: {e}")
    print(f"{moved} of {len(plan)} files moved successfully.")


#how many flps modified
#if 1 make new audio subfolder in flp folder
#if >2 or 0 move to quarantine
#use shutil.copy2() to save metadata
fl_dir = dir_finder()
dir_scan(fl_dir)
#mk_dir(fl_dir)
#file_move(fl_dir)
#copy_audio(fl_dir)
draft__flps(fl_dir)
draft_audio(fl_dir, plan)
if show_draft(plan) == True:
    do_moves(plan)
    print("Complete!")
else:
    print("Cancelled, no files were moved.")



"""
Testing Notes:
Remove-Item test_run -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item test_master test_run -Recurse
"test_run", "y" | python fl_organise.py
Get-ChildItem test_run -Recurse -File -Name

Delete old test run
Make instance for new run
Test run
View children to ensure they mvoed correctly
"""