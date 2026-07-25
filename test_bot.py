import requests

def test():
    tokens = [
        "8018845417:AAEY3Lfceh45Er64Rd9GI7LSu9HTVzuDXTk",
        "8018845417:AAEY3Lfceh45Er64Rd9GI7LSu9H_TVzuDXTk",
        "8018845417:AAEY3Lfceh45Er64Rd9GI7LSu9H-TVzuDXTk"
    ]
    for t in tokens:
        try:
            r = requests.get(f"https://api.telegram.org/bot{t}/getMe")
            print(f"{t}: {r.status_code}")
            if r.status_code == 200:
                print(f"Success! Response: {r.text}")
                return
        except Exception as e:
            print(e)
            
test()
