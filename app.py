from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# বাংলা লেখা যাতে \u09b8 আকারে না আসে
app.config['JSON_AS_ASCII'] = False
try:
    app.json.ensure_ascii = False
except Exception:
    pass

def fetch_from_network(uid, server="BD"):
    """৪টি পৃথক ব্যাকআপ ক্লাউড গেটওয়ে থেকে ডাটা ফেচ করার সিস্টেম"""
    server = server.upper()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }

    # গেটওয়ে ১: ফাস্ট Vercel গ্লোবাল ক্লাউড ইঞ্জিন
    try:
        url1 = f"https://ffdvinh09-info.vercel.app/player-info?region={server}&uid={uid}"
        r1 = requests.get(url1, headers=headers, timeout=5)
        if r1.status_code == 200:
            res1 = r1.json()
            b = res1.get("basicInfo") or res1.get("basicinfo") or {}
            nick = b.get("nickname") or b.get("Nickname")
            if nick:
                return {
                    "accountId": str(b.get("accountId", uid)),
                    "nickname": nick,
                    "region": b.get("region", server),
                    "level": b.get("level", "N/A"),
                    "likes": b.get("liked", b.get("likes", "N/A"))
                }
    except Exception:
        pass

    # গেটওয়ে ২: R-Gen Vercel API ক্লাস্টার
    try:
        url2 = f"https://r-gengpt-api.vercel.app/api/freefire/info?uid={uid}&region={server.lower()}"
        r2 = requests.get(url2, headers=headers, timeout=5)
        if r2.status_code == 200:
            res2 = r2.json()
            data = res2.get("data") or res2.get("basicInfo") or res2
            b = data.get("basicInfo") or data.get("basicinfo") or data
            nick = b.get("nickname") or b.get("Nickname") or b.get("AccountName")
            if nick:
                return {
                    "accountId": str(b.get("accountId", uid)),
                    "nickname": nick,
                    "region": b.get("region", server),
                    "level": b.get("level", "N/A"),
                    "likes": b.get("likes", b.get("liked", "N/A"))
                }
    except Exception:
        pass

    # গেটওয়ে ৩: সেকেন্ডারি কমিউনিটি মিরর
    try:
        url3 = f"https://freefireinfo-zy9l.onrender.com/api/v1/player-profile?uid={uid}&server={server}"
        r3 = requests.get(url3, headers=headers, timeout=6)
        if r3.status_code == 200:
            res3 = r3.json()
            b = res3.get("basicinfo") or res3.get("basicInfo") or {}
            nick = b.get("nickname") or b.get("Nickname")
            if nick:
                return {
                    "accountId": str(b.get("accountid", uid)),
                    "nickname": nick,
                    "region": b.get("region", server),
                    "level": b.get("level", "N/A"),
                    "likes": b.get("likes", "N/A")
                }
    except Exception:
        pass

    # গেটওয়ে ৪: অফিশিয়াল Garena Shop সেশন রাউটার
    try:
        s = requests.Session()
        s.headers.update({
            "User-Agent": headers["User-Agent"],
            "Content-Type": "application/json",
            "Origin": "https://shop.garena.sg",
            "Referer": "https://shop.garena.sg/app/100067/id"
        })
        s.get("https://shop.garena.sg/app/100067/id", timeout=3)
        r4 = s.post("https://shop.garena.sg/api/auth/player_id_login", json={"app_id": 100067, "login_id": str(uid)}, timeout=4)
        if r4.status_code == 200:
            d = r4.json()
            if "nickname" in d:
                return {
                    "accountId": str(uid),
                    "nickname": d.get("nickname"),
                    "region": d.get("region", server),
                    "level": "N/A",
                    "likes": "N/A"
                }
    except Exception:
        pass

    return None


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "api_name": "pavelcodex player api",
        "developer": "pavelcodex",
        "status": "Online",
        "format": "/api/v1/player-profile?uid={uid}&server=BD"
    })

@app.route('/api/v1/player-profile', methods=['GET'])
def player_profile():
    uid = request.args.get('uid')
    server = request.args.get('server', 'BD')
    
    if not uid:
        return jsonify({
            "api_name": "pavelcodex player api",
            "status": 400,
            "error": "Missing parameter: 'uid' প্রদান করা বাধ্যতামূলক।"
        }), 400

    # প্লেয়ার ইনফো বের করা
    player_data = fetch_from_network(uid=uid, server=server)

    if player_data:
        return jsonify({
            "api_name": "pavelcodex player api",
            "developer": "pavelcodex",
            "status": 200,
            "basicinfo": player_data
        }), 200
    else:
        return jsonify({
            "api_name": "pavelcodex player api",
            "status": 404,
            "error": "Player not found! UID সঠিক কিনা চেক করুন।"
        }), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)