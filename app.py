from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# বাংলা টেক্সট যাতে পরিষ্কার দেখা যায় (\u09b8 এর বদলে)
app.config['JSON_AS_ASCII'] = False
try:
    app.json.ensure_ascii = False
except Exception:
    pass

def fetch_player_data(uid, server="BD"):
    """২৪ ঘণ্টা অ্যাক্টিভ থাকা ৩টি হাই-স্পিড গেটওয়ে থেকে ডাটা খোঁজা"""
    uid = str(uid).strip()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }

    # গেটওয়ে ১: glob-info2 (সর্বোচ্চ আপটাইম বিশিষ্ট Vercel ইঞ্জিন)
    try:
        url1 = f"https://glob-info2.vercel.app/info?uid={uid}"
        r1 = requests.get(url1, headers=headers, timeout=4)
        if r1.status_code == 200:
            res1 = r1.json()
            basic = res1.get("basicInfo") or res1.get("basicinfo") or {}
            nickname = basic.get("nickname") or basic.get("Nickname") or basic.get("AccountName")
            if nickname:
                return {
                    "accountId": str(basic.get("accountId", uid)),
                    "nickname": nickname,
                    "region": basic.get("region", server),
                    "level": str(basic.get("level", "N/A")),
                    "likes": str(basic.get("liked", basic.get("likes", "N/A")))
                }
    except Exception:
        pass

    # গেটওয়ে ২: wzapiinfo (Walker FF গ্লোবাল ক্লাউড মাইক্রোসার্ভিস)
    try:
        url2 = f"https://wzapiinfo.vercel.app/get?uid={uid}"
        r2 = requests.get(url2, headers=headers, timeout=4)
        if r2.status_code == 200:
            res2 = r2.json()
            basic = res2.get("basicInfo") or res2.get("basicinfo") or res2.get("data") or {}
            nickname = basic.get("nickname") or basic.get("Nickname") or basic.get("AccountName")
            if nickname:
                return {
                    "accountId": str(basic.get("accountId", uid)),
                    "nickname": nickname,
                    "region": basic.get("region", server),
                    "level": str(basic.get("level", "N/A")),
                    "likes": str(basic.get("liked", basic.get("likes", "N/A")))
                }
    except Exception:
        pass

    # গেটওয়ে ৩: R-Gen Vercel ক্লাস্টার (BD সার্ভার)
    try:
        url3 = f"https://r-gengpt-api.vercel.app/api/freefire/info?uid={uid}&region={server.lower()}"
        r3 = requests.get(url3, headers=headers, timeout=4)
        if r3.status_code == 200:
            res3 = r3.json()
            info = res3.get("data") or res3.get("basicInfo") or res3
            basic = info.get("basicInfo") or info.get("basicinfo") or info
            nickname = basic.get("nickname") or basic.get("Nickname") or basic.get("AccountName")
            if nickname:
                return {
                    "accountId": str(basic.get("accountId", uid)),
                    "nickname": nickname,
                    "region": basic.get("region", server),
                    "level": str(basic.get("level", "N/A")),
                    "likes": str(basic.get("likes", basic.get("liked", "N/A")))
                }
    except Exception:
        pass

    return None


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "api_name": "pavelcodex player api",
        "developer": "pavelcodex",
        "status": "Online 100%",
        "format": "/api/v1/player-profile?uid={uid}&server=BD"
    })

@app.route('/api/v1/player-profile', methods=['GET'])
def player_profile():
    uid = request.args.get('uid')
    server = request.args.get('server', 'BD').upper()
    
    if not uid:
        return jsonify({
            "api_name": "pavelcodex player api",
            "status": 400,
            "error": "Missing parameter: 'uid' প্রদান করা আবশ্যক।"
        }), 400

    # প্লেয়ার ডাটা সংগ্রহ
    player_data = fetch_player_data(uid=uid, server=server)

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
