"""Read Yongsan's movie dates and IMAX listings once using ordinary HTTPS."""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

SITE = os.environ.get("CGV_SITE_NO", "0013")
MOVIE = os.environ.get("CGV_MOV_NO", "30001790")
FIRST_DAY = os.environ.get("CGV_FIRST_DAY", "20261221")


def fetch(endpoint, **extra):
    params = urlencode(dict(coCd="A420", siteNo=SITE, movNo=MOVIE, **extra))
    with urlopen(f"https://cgv.co.kr/api/v1/booking/{endpoint}?{params}", timeout=20) as response:
        body = json.load(response)
    if body.get("statusCode") != 0 or not isinstance(body.get("data"), list):
        raise ValueError("상영 데이터 형식 미확인")
    return body["data"]


def main():
    dates = fetch("searchSiteScnscYmdListByMov")
    days = sorted({row["scnYmd"] for row in dates if row["scnYmd"] >= FIRST_DAY})
    count = 0
    for day in days:
        for row in fetch("searchSchByMov", scnYmd=day, rtctlScopCd="08"):
            room = " ".join(str(row.get(k) or "") for k in ("expoScnsNm", "scnsNm", "movkndDsplNm"))
            if "IMAX" in room.upper():
                print(day, room.strip(), row.get("scnsrtTm"), "잔여석", row.get("frSeatCnt"))
                count += 1
    print(f"대상 날짜 {len(days)}개, 편성된 IMAX {count}회차 (판매 상태 별도 확인)")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as exc:
        raise SystemExit(f"HTTP {exc.code} · 조회 중단, 예매 여부 미확인")
    except (URLError, OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"조회 실패 · 예매 여부 미확인 ({type(exc).__name__})")
