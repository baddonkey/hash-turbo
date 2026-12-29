"""Everything that is said, in English. Each sentence is also one caption. texts_fr.py and so on: the other languages."""
import importlib
import sys

LANGS = ("en", "fr", "it", "rm", "de")
LANG = next((a for a in sys.argv[1:] if a in LANGS), "en")
SUFFIX = "" if LANG == "en" else f"-{LANG}"      # of everything in build


def load(lang=LANG):
    return importlib.import_module("texts" if lang == "en" else f"texts_{lang}")


TRAINING = {
    "intro": "Welcome to hash-turbo. It creates checksums for your files, and tells you later whether anything has changed. It runs on Windows, Linux, and macOS. In the next few minutes, you'll learn how to create checksums, verify them, and clean up checksum files.",
    "what": "First, a quick word on checksums. A checksum is like a fingerprint of a file. If even a single letter changes, the fingerprint is a completely different one.",
    "win": "The window has four tabs: Hash, Verify, Sanitize, and Settings. Let's start with Hash.",
    "hash1": "Click Add Folder, and choose the folder you'd like to protect. You can also add single files, or just drag them into the window.",
    "hash2": "hash-turbo fills in the base folder, and the name of the output file. The checksum file is placed next to your folder, so the folder itself stays untouched.",
    "hash3": "Recursive includes all subfolders. And with relative paths, the checksum file still works after you copy everything to another drive.",
    "hash4": "Under Algorithm, SHA-256 is a good choice. If you need a different one, you'll find it in the list.",
    "hash5": "The format is either GNU or BSD. GNU works with common tools, like sha256sum. And the path separator writes the paths for Linux and macOS, or for Windows.",
    "hash6": "Now, click Hash. The result shows one line for each file: first the checksum, and then the path.",
    "hash7": "The checksum file is already saved. With Open, you can look at it in your editor.",
    "ver1": "Some time later, you'd like to know if everything is still intact. Switch to Verify, click Load Hash File, and choose your checksum file.",
    "ver2": "Its content appears on the right. hash-turbo looks for your files next to the checksum file. If they are somewhere else, tick Custom base dir, and choose the folder.",
    "ver3": "Now, click Verify. Every file is read again, and compared with its checksum. OK means that the file is unchanged.",
    "ver4": "But what if something goes wrong? Let's change one file, delete another, and add a new one.",
    "ver5": "Click Verify again. Failed means that the content has changed. Missing means that the file is gone. And New means that there is no checksum for this file yet.",
    "ver6": "Every check also writes a report. Click Open Report to read it, or keep it for your records.",
    "ver7": "New files are only listed while Detect new files is ticked. New files outside the folder are ignored if the checksum file is named after it. Untick Ignore new files outside the folder to see those, too. You can usually leave these options as they are.",
    "san1": "Checksum files from other tools are sometimes a bit messy. That's what Sanitize is for. Load the file, just like before.",
    "san2": "This one has long Windows paths, checksums in capital letters, and a duplicate line.",
    "san3": "Choose the output format, the path separator, and how the checksums are written. You can also sort the lines by path.",
    "san4": "Strip prefix removes the beginning of each path. And Deduplicate removes the lines you have twice.",
    "san5": "Then, click Transform. The result is saved as a new file, and your original stays as it is.",
    "set1": "In the Settings, you choose the defaults: the algorithm, the path mode, the output format, and the path separator.",
    "set2": "The theme can be light, dark, or the same as your system. And hash-turbo speaks five languages: English, German, French, Italian, and Romansh.",
    "set3": "Further down, you can list files to skip, like Thumbs.db, or hidden files. Write one pattern per line.",
    "cli1": "Do you prefer the terminal? The same functions are there as commands. Hash creates the checksum file, and verify checks it.",
    "cli2": "If a file has changed, the exit code is one. So your scripts and backup jobs can react to it.",
    "outro": "And that's it! hash-turbo is free and open source, for Windows, Linux, and macOS. You'll find the user manual in the Help menu. Thanks for watching, and take good care of your files.",
}
REEL = {
    "hook": "One of these files is damaged. Can you spot it?",
    "meet": "Meet hash-turbo. It gives every file a fingerprint.",
    "hash": "Add a folder, click Hash, and every file gets its own checksum.",
    "verify": "Later, one click tells you what was changed, what is missing, and what is new.",
    "algo": "Choose from ten algorithms, from MD5 to SHA-512, and BLAKE2.",
    "sanitize": "Got a messy checksum file? Clean it up, sort it, and convert it, in a single step.",
    "cli": "Prefer the terminal? Use the same functions in your own scripts.",
    "platforms": "And it runs everywhere: from Windows, to Linux, to macOS.",
    "cta": "hash-turbo. Free, and open source. Know that your files are still your files.",
}
CARDS = {
    "tagline": "Create, verify and clean up checksums",
    "start": "Getting started",
    "invented": "All files in this video are invented. Waiting times are shortened.",
    "fingerprint": "A fingerprint for every file",
    "free": "Free and open source, MIT licence",
    "manual": "User manual: Help menu",
    "demo": "Demo with invented files, waiting times shortened",
    "damage": ("one bit changed", "deleted", "added"),
    "words": ("Meet you at 8", "Meet you at 9"),
}
SPOKEN = {  # the captions keep the spelling on the left
    "hash-turbo": "hash turbo", "sha256sum": "shah two five six sum", "SHA-256": "shah two fifty six",
    "SHA-512": "shah five twelve", "BLAKE2": "blake two", "MD5": "M D five", "GNU": "G N U", "BSD": "B S D",
    "macOS": "mac O S", "Thumbs.db": "thumbs dot D B", "base dir": "base dur",
}
