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
#-go over flp files only in root directory (non recursive, so binary search??)
def dir_scan(fl_dir):
    print("---Unorganized .flp files found--")
    dir_list = list(fl_dir.glob("*.flp"))
    for flp_file in fl_dir.glob("*.flp"):
        #.name gives name+ file type, .stem gives name wihtout file type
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

#Create and Move Project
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
                safe_move(audio_file, quarantine, fl_dir)
            else: 
                print(f"{audio_file.name} didn't match any projects, left in root folder")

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
#how many flps modified
#if 1 make new audio subfolder in flp folder
#if >2 or 0 move to quarantine
#use shutil.copy2() to save metadata
fl_dir = dir_finder()
dir_scan(fl_dir)
mk_dir(fl_dir)
file_move(fl_dir)
#copy_audio(fl_dir)
print("Organization Complete!")
