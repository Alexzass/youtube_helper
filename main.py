import sys
import requests
import os
import json

from dotenv import load_dotenv

load_dotenv()

refresh_tokens: dict[str, dict[str, str]] = json.loads(os.getenv("TOKEN"))
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")

def load_access(category: str):
    access_tokens: dict[str, str] = {}

    print(f"([INFO]) : Beginning access token retrieval...")
    for name, token in refresh_tokens[category].items():
        res = requests.post(
            "https://oauth2.googleapis.com/token",
            data = {
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "refresh_token": token,
                "grant_type": "refresh_token"
            }
        )
        if not res.ok:
            print(f"([ERROR]) : Failed to load access token for [{name}] in category [{category}]!")
            continue

        access_tokens[name] = res.json()["access_token"]
        print(f"([SUCCESS]) : Loaded [{name}] in category [{category}] succesfully.")
    
    print("([SUCCESS]) : Finished loading access tokens.")
    return access_tokens

def parse_args(args: list[str]) -> tuple[str, str, str, str, list[str]]:
    category = ""
    file = ""
    name = []
    description = ""
    tags = []

    for (i, arg) in enumerate(args[1::]):
        if arg == "-name":
            temp = []
            for word in args[i+2::]:
                if not word.startswith("-"):
                    temp.append(word)
                else: 
                    break

            name = " ".join(temp)

        if arg == "-desc":
            temp = []
            for word in args[i+2::]:
                if not word.startswith("-"):
                    temp.append(word)
                else: 
                    break

            description = " ".join(temp)

        if arg == "-cat":
            category = args[1::][i+1]

        if arg == "-file":
            file = args[1::][i+1]

        if arg == "-tags":
            for word in args[i+2::]:
                if not word.startswith("-"):
                    tags.append(word)
                else: 
                    break

    return (category, file, name, description, tags)


def upload(metadata, file, tokens: dict[str, dict[str, str]]):
    print(f"([INFO]) : Beginning video uploads...")
    for name, token in tokens.items():
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/*",
            "X-Upload-Content-Length": str(os.path.getsize(file)),
        }

        print(f"([INFO]) : Trying to initialize upload for [{name}]...")

        init_res = requests.post(
            "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
            headers=headers,
            data=json.dumps(metadata)
        )

        if not init_res.ok:
            print(f"([ERROR]) : Failed to initialize video upload for [{name}]!")
        else:
            print(f"([SUCCESS]) : Initialized video upload for [{name}].")

        upload_url = init_res.headers["Location"]

        print(f"([INFO]) : Reading the file at [{str(os.path.abspath(file))}] into a buffer...")

        with open(os.path.abspath(file), "rb") as f:
            buf = f.read()

        if not buf:
            print(f"([ERROR]) : Failed to read [{str(os.path.abspath(file))}] into a buffer!")
        else:
            print(f"([SUCCESS]) : Successfully read [{str(os.path.abspath(file))}] into a buffer.")

        print(f"([INFO]) : Trying to upload video to [{name}]...")

        res = requests.put(
            upload_url,
            headers={"Content-Type": "video/*"},
            data=buf
        )

        if not res.ok:
            print(f"([ERROR]) : Failed to upload video for [{name}]!")
        else:
            print(f"([SUCCESS]) : Succesfully uploaded video for [{name}].")

            

if __name__ == "__main__":
    args = sys.argv
    (category, file, name, description, tags) = parse_args(args)

    access_tokens = load_access(category)

    metadata = {
        "snippet": {"title": name, "description": description, "tags": tags},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
    }

    upload(metadata, file, access_tokens)

    print(f"([SUCCESS]) : All uploads finished")