# 러닝 스타일과 부상 카드뉴스 (9장)

- 지시(2026-12-22 대표): Urbaczka 2026 번역본으로 "항상 하던 스타일대로" → 스타일 중심으로 변경, 러닝 스타일 그래픽 제작.
- 기획·문구 이력: storyboard.md (v4). 대화방: r-center-office `talk/2026-12-22-cadence-cardnews.md`.
- v2(2026-12-22 대표 "사진이 짜친다", "신발 추천 게시물을 봐야 해"): 직접 그린 만화 러너·색 칸을 걷어내고 실사 누끼·검은 실루엣+3D 이모지·실제 영상으로 바꿈. 5장은 토론 결론대로 "아직 참고만"(대화방 r-center-office `talk/2026-12-22-shin-injury-ci.md`).
- v3(2026-12-22 대표 문구): 스타일·듀티팩터·착지 패턴은 뚜렷한 차이 없음 → 케이던스는 무릎과 관련(9.7스텝, 오즈 27%↓) → 적정 케이던스는 모름 → 180 강요 안 함 → 무릎 아픈 러너에겐 힌트. 정강이·훈련량은 캡션으로만. 케이던스와 전체 부상 18%(v2 누락)를 캡션에 추가.
- 다시 만들기: `source/make_figs.py <논문 PDF>`(그래프) → `source/make_photos.py <신발 추천 1장 프레임>`(누끼·이모지) → `source/build.py` → cardkit render·extract·build_pptx·verify·deliver → `source/make_videos.py`(3·8장 MP4). PowerShell에서 `[Console]::OutputEncoding`을 UTF-8로 맞추고 돌린다(Git Bash에서 부르면 한글 추출이 깨져 PPTX 검증이 FAIL).
- 게시용: 3·8장은 MP4(소리 없음), 나머지는 PNG. PPTX의 3·8장은 정지 사진.

| 재료 | 쓰인 장 | 출처 |
|---|---|---|
| runners_sheet_codex.png | 1·2·4 | 고덕현 박사(Codex) 이미지 생성, 실제 인물 아님 |
| watch_codex.jpg | 7 | running-duty-factor에서 쓴 Codex 이미지 + 180·금지 표시 |
| crowd.mp4 | 3 | Pexels 12510401, Matthias Groeneveld |
| legs.mp4 | 8 | Pexels 8344806, Kampus Production |
| happy_pexels29485415.jpg | 9 | Pexels 29485415 |
| emoji3d.png | 1 | 대표의 신발 추천 게시물 1장 이모지 |
| 그림 4, 표 1 | 4·5·6 | Urbaczka 2026, CC BY 4.0 |

- Pexels 라이선스(2026-12-22 확인): 무료 사용·편집 가능, 출처 표시 의무 없음, 알아볼 수 있는 사람을 나쁘게 보이게 쓰지 않는다.
- 자세 사진은 스타일 이해를 돕는 예시이며 연구에서 잰 자세가 아니다.
