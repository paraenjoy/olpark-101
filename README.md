# OlPark 101 (올팍 101)

An English, mobile-first guide for foreign visitors going to concerts at Seoul Olympic Park:
which station exit and park gate to use for each venue, when the park's car parks fill up,
which lawns are open, and Korean phrases to show staff.

Entry for the 2026 KSPO&CO public data contest (한국체육산업개발 공공데이터 활용 경진대회).

- Live site: https://paraenjoy.github.io/olpark-101/
- Data: KSPO&CO open datasets on data.go.kr, used under KOGL Type 1 (공공누리 제1유형).
- Independent guide. Not operated by Olympic Park or KSPO&CO.

## Build

```
pip install qrcode
python3 build/build_v3.py build/data build/src .
```

`build/data` holds the KSPO&CO CSV exports used by the site. `DESIGN.md` describes the design rules.

## Version history

- **Submitted version**: commit `9d1765a`, live at the contest deadline (2026-12-01 18:00 KST).
- Later commits are design improvements made after submission. The service plan and data are unchanged.
