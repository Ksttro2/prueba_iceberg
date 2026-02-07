import requests
import hashlib
import json
import time
import requests

cookies = {
    'cna': 'E4YOIgv4VQACAbUzIsRXi7vz',
    'cookie2': '19fefe9f81383d973f56512648a482cd',
    'mtop_partitioned_detect': '1',
    '_m_h5_tk': '94d6db630341aff5be3973b518768e73_1770503332376',
    '_m_h5_tk_enc': '8c932be2e1512925eea60d2bd4c76cb9',
    'xlly_s': '1',
    '_samesite_flag_': 'true',
    't': 'd19b9097a3fd85a9be66acba028d9d9d',
    '_tb_token_': 'ee43be788e5be',
    'isg': 'BBISyOWYryreDdNWqk7un5lyY9j0Ixa9WkpZZ9xrJkWw77LpxLLIzRgMW1NTn45V',
    'tfstk': 'gscqXowWZIdVfIKn82VwTZx-BYFx45-QifZ_SV0gloq01KEgjVn851giGcoZYm5jfVxxbfro4qwshILZbDm4CRc_ff7xaD51GnpxS1P_sHtBOBgxl5FMA3V1bzEYW4qMP-VqZER7sHtBOAOOjxVil0lo_70u2PzGj5mGq4q871fijo2lqyzLslmijuXu7rb0oPqcruq8S5qij5YrruUaslmgsUuow7ciwwzanEcNNI1h5tyzxqqPs1S8u-qH9u5Gsbzqzk0cz1fiaryqaaLFnTyjI2eKGVRNwSgEE74IkI5ztq4EcuiHt_PoP4m_pYKOO8nr_Rc0HNXmzfr4Kj2P5sgUMPmgQYKFOrPjUJlqHFIooDZqKS318ngzLYyLr8bNnSMIRfeniISLVJUZcuiHt_PuIgzAXzxGqfHVjO20yzrBzUSENjL45vyOkOBTEWUzAEafBOe0yzrBzUWOB84LzkTbl',
}

headers = {
    'accept': 'application/json',
    'accept-language': 'es-419,es;q=0.9,en;q=0.8',
    'content-type': 'application/x-www-form-urlencoded',
    'origin': 'https://www.goofish.com',
    'priority': 'u=1, i',
    'referer': 'https://www.goofish.com/',
    'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
    # 'cookie': 'cna=E4YOIgv4VQACAbUzIsRXi7vz; cookie2=19fefe9f81383d973f56512648a482cd; mtop_partitioned_detect=1; _m_h5_tk=94d6db630341aff5be3973b518768e73_1770503332376; _m_h5_tk_enc=8c932be2e1512925eea60d2bd4c76cb9; xlly_s=1; _samesite_flag_=true; t=d19b9097a3fd85a9be66acba028d9d9d; _tb_token_=ee43be788e5be; isg=BBISyOWYryreDdNWqk7un5lyY9j0Ixa9WkpZZ9xrJkWw77LpxLLIzRgMW1NTn45V; tfstk=gscqXowWZIdVfIKn82VwTZx-BYFx45-QifZ_SV0gloq01KEgjVn851giGcoZYm5jfVxxbfro4qwshILZbDm4CRc_ff7xaD51GnpxS1P_sHtBOBgxl5FMA3V1bzEYW4qMP-VqZER7sHtBOAOOjxVil0lo_70u2PzGj5mGq4q871fijo2lqyzLslmijuXu7rb0oPqcruq8S5qij5YrruUaslmgsUuow7ciwwzanEcNNI1h5tyzxqqPs1S8u-qH9u5Gsbzqzk0cz1fiaryqaaLFnTyjI2eKGVRNwSgEE74IkI5ztq4EcuiHt_PoP4m_pYKOO8nr_Rc0HNXmzfr4Kj2P5sgUMPmgQYKFOrPjUJlqHFIooDZqKS318ngzLYyLr8bNnSMIRfeniISLVJUZcuiHt_PuIgzAXzxGqfHVjO20yzrBzUSENjL45vyOkOBTEWUzAEafBOe0yzrBzUWOB84LzkTbl',
}


APP_KEY = "34839810"
API = "mtop.taobao.idle.pc.detail"
URL = f"https://h5api.m.goofish.com/h5/{API}/1.0/"

def token_from_m_h5_tk(m_h5_tk: str) -> str:
    return m_h5_tk.split("_", 1)[0]

def make_sign(token: str, t_ms: str, app_key: str, data_str: str) -> str:
    raw = f"{token}&{t_ms}&{app_key}&{data_str}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()

item_id = "1013071198630"

# 👇 payload exacto para detail
payload = {"itemId": item_id}
data_str = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

t_ms = str(int(time.time() * 1000))
token = token_from_m_h5_tk(cookies["_m_h5_tk"])
sign = make_sign(token, t_ms, APP_KEY, data_str)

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

data = {"data": data_str}

response = requests.post(
    URL,
    params=params,
    cookies=cookies,
    headers=headers,
    data=data,
    timeout=(5, 10),
)
response.raise_for_status()

resp = response.json()
print(resp.get("ret"))

d = resp.get("data") or {}
item = d.get("itemDO") or {}
seller = d.get("sellerDO") or {}
track = d.get("trackParams") or {}

imagenes = [x.get("url") for x in item.get("imageInfos", []) if isinstance(x, dict) and x.get("url")]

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
    "SELLER_ID": str(seller.get("sellerId") or ""),
}

print(resultado)
