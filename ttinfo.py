
import requests
import re
import json
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

COUNTRIES = {
    "US": ("United States", "🇺🇸"),
    "GB": ("United Kingdom", "🇬🇧"),
    "BD": ("Bangladesh", "🇧🇩"),
    "IN": ("India", "🇮🇳"),
    "CA": ("Canada", "🇨🇦"),
    "AU": ("Australia", "🇦🇺"),
    "BR": ("Brazil", "🇧🇷"),
    "FR": ("France", "🇫🇷"),
    "DE": ("Germany", "🇩🇪"),
    "IT": ("Italy", "🇮🇹"),
    "ES": ("Spain", "🇪🇸"),
    "JP": ("Japan", "🇯🇵"),
    "CN": ("China", "🇨🇳"),
    "RU": ("Russia", "🇷🇺"),
    "MX": ("Mexico", "🇲🇽"),
    "ZA": ("South Africa", "🇿🇦"),
    "KR": ("South Korea", "🇰🇷"),
    "NG": ("Nigeria", "🇳🇬"),
    "PK": ("Pakistan", "🇵🇰"),
    "EG": ("Egypt", "🇪🇬"),
    "TR": ("Turkey", "🇹🇷"),
    "ID": ("Indonesia", "🇮🇩"),
    "PH": ("Philippines", "🇵🇭"),
    "VN": ("Vietnam", "🇻🇳"),
    "TH": ("Thailand", "🇹🇭"),
    "AR": ("Argentina", "🇦🇷"),
    "CL": ("Chile", "🇨🇱"),
    "CO": ("Colombia", "🇨🇴"),
    "PE": ("Peru", "🇵🇪"),
    "NZ": ("New Zealand", "🇳🇿"),
    "SG": ("Singapore", "🇸🇬"),
    "MY": ("Malaysia", "🇲🇾"),
    "SA": ("Saudi Arabia", "🇸🇦"),
    "AE": ("United Arab Emirates", "🇦🇪"),
    "IE": ("Ireland", "🇮🇪"),
    "NL": ("Netherlands", "🇳🇱"),
    "BE": ("Belgium", "🇧🇪"),
    "CH": ("Switzerland", "🇨🇭"),
    "SE": ("Sweden", "🇸🇪"),
    "NO": ("Norway", "🇳🇴"),
    "DK": ("Denmark", "🇩🇰"),
    "FI": ("Finland", "🇫🇮")
}


def get_info(username):
    username = username.strip().lstrip("@")

    if not re.fullmatch(r"[A-Za-z0-9._]{1,24}", username):
        return {"error": "Invalid username"}

    url = f"https://www.tiktok.com/@{username}"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 10) "
            "AppleWebKit/537.36 Chrome/120.0.0.0 "
            "Mobile Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )
        response.raise_for_status()

        html = response.text

        match = re.search(
            r'<script[^>]*id=["\']__UNIVERSAL_DATA_FOR_REHYDRATION__["\'][^>]*>(.*?)</script>',
            html,
            re.DOTALL
        )

        if not match:
            return {
                "error": "TikTok profile data not found",
                "username": username
            }

        data = json.loads(match.group(1))

        def find_user(obj):
            if isinstance(obj, dict):
                if "userInfo" in obj:
                    info = obj["userInfo"]
                    if isinstance(info, dict) and "user" in info:
                        return info

                for value in obj.values():
                    result = find_user(value)
                    if result:
                        return result

            elif isinstance(obj, list):
                for value in obj:
                    result = find_user(value)
                    if result:
                        return result

            return None

        user_info = find_user(data)

        if not user_info:
            return {"error": "User information unavailable"}

        user = user_info.get("user", {})
        stats = user_info.get("stats", {})

        user_id = user.get("id", "")
        region = user.get("region", "")

        country_name, country_flag = COUNTRIES.get(
            region, (region, "")
        )

        created_date = None

        try:
            if user_id:
                binary = bin(int(user_id))[2:].zfill(64)
                timestamp = int(binary[:31], 2)

                created_date = datetime.fromtimestamp(
                    timestamp
                ).strftime("%Y-%m-%d %H:%M:%S")

        except (ValueError, OverflowError, OSError):
            pass

        return {
            "username": username,
            "secuid": user.get("secUid", ""),
            "name": user.get("nickname", ""),
            "followers": stats.get("followerCount", 0),
            "following": stats.get("followingCount", 0),
            "likes": stats.get("heart", 0),
            "videos": stats.get("videoCount", 0),
            "private": user.get("privateAccount", False),
            "country": country_name,
            "country_flag": country_flag,
            "created_date": created_date,
            "id": user_id,
            "bio": user.get("signature", ""),
            "Api_Owner": "@Al_Nayeem756",
            "Telegram": "@Cyber_Force756",
            "Developer": "@Al_Nayeem756"
        }

    except requests.Timeout:
        return {"error": "Request timed out"}

    except requests.RequestException as e:
        return {"error": f"Network error: {str(e)}"}

    except (ValueError, TypeError, KeyError) as e:
        return {"error": f"Data parsing error: {str(e)}"}


# HOME ROUTE
@app.route("/")
def home():
    return jsonify({
        "status": "online",
        "message": "TikTok Info API",
        "developer": "@Al_Nayeem756",
        "usage": "/api?username=example"
    })


# API ROUTE
@app.route("/api", methods=["GET"])
def api():
    username = request.args.get("username", "").strip()

    if not username:
        return jsonify({
            "error": "Please provide a username",
            "example": "/api?username=example"
        }), 400

    result = get_info(username)

    return jsonify(result)


# LOCAL RUN
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    
