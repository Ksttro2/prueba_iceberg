import hashlib
import json
import time
from urllib.parse import urlparse, parse_qs
import requests
import os
from dotenv import load_dotenv

# Carga las variables desde el archivo .env
load_dotenv()

# Accede a las variables usando os.getenv()
PROXY = os.getenv('PROXY')


APP_KEY = "34839810"
API = "mtop.taobao.idle.pc.detail"
BASE_URL = f"https://h5api.m.goofish.com/h5/{API}/1.0/"


def _get_item_id(product_url: str) -> str:
    qs = parse_qs(urlparse(product_url).query)
    item_id = qs.get("id", [None])[0]
    if not item_id:
        raise ValueError("Invalid Goofish URL, missing ?id=")
    return str(item_id)


def _token_from_m_h5_tk(m_h5_tk: str) -> str:
    return m_h5_tk.split("_", 1)[0]


def _make_sign(token: str, t_ms: str, app_key: str, data_str: str) -> str:
    raw = f"{token}&{t_ms}&{app_key}&{data_str}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def scrape_pdp(url: str) -> dict:
    item_id = _get_item_id(url)

    cookies = {
        "cna": "E4YOIgv4VQACAbUzIsRXi7vz",
        "cookie2": "19fefe9f81383d973f56512648a482cd",
        "mtop_partitioned_detect": "1",
        "_m_h5_tk": "94d6db630341aff5be3973b518768e73_1770503332376",
        "_m_h5_tk_enc": "8c932be2e1512925eea60d2bd4c76cb9",
        "xlly_s": "1",
        "_samesite_flag_": "true",
        "t": "d19b9097a3fd85a9be66acba028d9d9d",
        "_tb_token_": "ee43be788e5be",
        "isg": "BBISyOWYryreDdNWqk7un5lyY9j0Ixa9WkpZZ9xrJkWw77LpxLLIzRgMW1NTn45V",
        "tfstk": "gWkjh0ObdZbfg7xvWZ-PRsEfq5ys13JF5GZtxcBVX-eAWNnLzqz43hv_Wq4r3ro4HdZt84g_sn4aWPgZXj-yLpommR2T5eJeL7PXUE3_DRFTehE_bNKzM_w6jJe98eJPagFDuRnqPYL_w0UuflCABVBRwlz8DsExWzF8vk7YBR39V8E_xsBYBOQRyka8WRetW0K7bzEYBR3t23Zia0X7YFa-chsbgJavsImzPOBtFuK0JmOApoDzcQUtmzTpJY_TGynYPOLf3Fw45zDpzQioRj34qV9BPR0o6VEsyaLaichSPog2RN4Znmk_umOvy0wul8HxOGBtV-a0wAFllUaKn0H3e7JpA0HoumDSbGpT42z-mxe6pH2bHre7qA8lHPG-6xP0IZLUichSPowd4eWURPQV1gNhCuaeV31Gs-lZzFIcThuLMuqba3t5kfVYquaeV31GsSEucz-WVZhG.",
    }

    headers = {
        "accept": "application/json",
        "accept-language": "es-419,es;q=0.9,en;q=0.8",
        "content-type": "application/x-www-form-urlencoded",
        "origin": "https://www.goofish.com",
        "priority": "u=1, i",
        "referer": "https://www.goofish.com/",
        "sec-ch-ua": "\"Not(A:Brand\";v=\"8\", \"Chromium\";v=\"144\", \"Google Chrome\";v=\"144\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-site",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    }

    data_str = json.dumps({"itemId": item_id}, ensure_ascii=False, separators=(",", ":"))

    t_ms = str(int(time.time() * 1000))
    token = _token_from_m_h5_tk(cookies["_m_h5_tk"])
    sign = _make_sign(token, t_ms, APP_KEY, data_str)

    params = {
        "jsv": "2.7.2",
        "appKey": APP_KEY,
        "t": t_ms,
        "sign": sign,
        "v": "1.0",
        "type": "originaljson",
        "accountSite": "xianyu",
        "dataType": "json",
        "timeout": "20000",
        "api": API,
        "sessionOption": "AutoLoginOnly",
        "spm_cnt": "a21ybx.item.0.0",
    }

    
    PROXIES = {"http": PROXY, "https": PROXY}

    data = {"data": data_str}

    r = requests.post(
        BASE_URL,
        params=params,
        cookies=cookies,
        headers=headers,
        data=data,
        proxies=PROXIES,
        timeout=(5, 10),
    )

    if r.status_code == 404:
        return {"error": "not_found", "ITEM_ID": item_id}

    r.raise_for_status()
    resp = r.json()

    ret = resp.get("ret") or []
    if any("FAIL" in x for x in ret):
        return {"error": "mtop_fail", "ITEM_ID": item_id, "ret": ret}

    d = resp.get("data") or {}
    if "itemDO" not in d:
        return {
            "error": "missing_itemDO",
            "ITEM_ID": item_id,
            "ret": ret,
            "data_keys": list(d.keys()),
        }

    track = d.get("trackParams") or {}
    item = d.get("itemDO") or {}
    seller = d.get("sellerDO") or {}

    imagenes = [
        x.get("url")
        for x in item.get("imageInfos", [])
        if isinstance(x, dict) and x.get("url")
    ]

    resultado = {
        "ITEM_ID": str(track.get("itemId") or item_id),
        "CATEGORY_ID": str(track.get("categoryId") or ""),
        "TITLE": item.get("title"),
        "IMAGES": imagenes,
        "SOLD_PRICE": item.get("soldPrice"),
        "BROWSE_COUNT": item.get("browseCnt"),
        "WANT_COUNT": item.get("wantCnt"),
        "COLLECT_COUNT": item.get("collectCnt"),
        "QUANTITY": item.get("quantity"),
        "GMT_CREATE": item.get("GMT_CREATE_DATE_KEY"),
        "SELLER_ID": str(seller.get("sellerId") or track.get("sellerId") or ""),
    }

    return resultado
