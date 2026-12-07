# 오시별 출연 행사 강조

- `index.html`: 수정된 단일 HTML. 이미지와 출연진 데이터를 내장하여 이 파일만 열어도 동작합니다.
- `oshi-main-cast.json`: 출연진 데이터 원본. 37개 참가 기록과 현재 오시 이외의 멤버까지 기록했습니다.
- `oshi-main-cast.csv`: 검토용 목록. 엑셀에서 열 수 있습니다. CSV 수정은 자동 반영되지 않으므로 실제 수정은 JSON에 합니다.
- `sync-main-cast.py`: JSON을 HTML에 삽입하고 CSV를 다시 만드는 스크립트. Python 3, 인터넷/추가 패키지 불필요.

## 기준

파일은 메인 출연(`main_performers`)과 게스트(`guest_performers`)를 별도로 기록합니다. HTML은 두 목록을 합쳐 완전히 같은 스타일로 강조합니다. 페스는 참가한 스테이지로 한정합니다. EXPO 입장만으로 전체 탤런트를 연결하지 않습니다. Meet/토크 행사의 해당 스테이지 출연진은 포함합니다. 과거 그룹 공연은 공연 당시 인원으로 고정해 두었습니다.

## 오시 추가

1. JSON의 `members`에서 멤버 ID를 확인합니다. 예: `suisei`, `pekora`, `fubuki`. `su`는 水宮枢이며 스이세이와 다릅니다.
2. HTML의 테마/버튼/슬라이드에 새 오시를 추가할 때 동일한 ID를 사용합니다. 기존 JSON에 등록된 멤버라면 행사 출연진을 재검색하거나 강조 코드를 수정할 필요가 없습니다.
3. JSON 데이터 자체를 수정했다면 같은 폴더에서 `python sync-main-cast.py`를 실행합니다. 다른 이름의 HTML에는 `python sync-main-cast.py index.html`처럼 경로를 지정할 수 있습니다.
4. 수정된 HTML을 기존 사이트에 배포합니다. JSON을 별도로 서버에서 읽지 않으므로 HTML만 배포해도 됩니다.

## 행사 추가/수정

`events`에 행사 ID, 원어 제목, 참가 범위, `main_performers`(멤버 ID 배열), 출처를 기록합니다. 화면의 `data-id`와 `event_id`가 같아야 합니다. 새 출연진 정보는 최초 한 번 확인해 저장합니다. `main_performers`에는 게스트를 넣지 않고 `guest_performers`에 기록합니다. `guest_status=not_reviewed`인 빈 목록은 게스트가 없다는 의미가 아닙니다. `confirmed_list_partial`은 일부 범위만 확인한 목록입니다.

`basis=existing_attendance_record`는 기존 참가 기록을 바탕으로 한 항목이며, 공식 출연진을 이번에 모두 재검증했다는 의미는 아닙니다. 미확인 사항은 `notes`에 남깁니다. 목록은 현재 참가한 행사만을 대상으로 하며, 모든 홀로라이브 행사의 데이터베이스가 아닙니다.
