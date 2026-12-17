# 공통 계약과 이관 계획

**v0.1.0 · DRAFT**. 중앙 저장소 관리자는 팀원 3이며 모든 소비 저장소 담당자가 검토합니다.
[Phase 0 ed722ef](https://github.com/humanoid-motion-lab/g1-failure-analysis/tree/ed722ef/src/g1_failure/contracts)의 스키마 6개를
동일 바이트로 가져왔습니다. 새 스키마 3개는 이번 DRAFT의 추가 제안입니다.

| 스키마 | 단위와 의미 |
| --- | --- |
| manifest | dataset_id/episode_id/segment_id 키, provenance, 결과·접근 근거, 원본 구간·단위·URI/hash |
| sim-to-real-pair | SIM_SUCCESS와 REAL_G1_FAILURE의 검증 로그 및 정책·명령·행동·초기조건·로봇 구성의 대응 증거 |
| joint-sample | episode_id/timestamp_s/joint_id 키, 위치·속도·목표·토크와 품질. 단위 rad, rad/s, rad, N·m |
| joint-graph-config | 출처·로봇·구간·전처리·추정·시각화·엔진을 고정하는 프로필 |
| joint-graph | 공통 노드·엣지 ID, 종류·방향·비음수 가중치, 부호·지연·프로필 해시 |
| run | Phase 0/A01~A06 호환 실행 기록 |
| team-run | 원래 run 형식에서 단계 ID 범위만 넓힌 제안. H01·S01·M01 등 다른 팀 단계에 사용합니다. |
| action-entry | 행동 ID·정의·포함/제외 기준·별칭. 데이터 구간은 manifest 키로 연결합니다. |
| g1-joint-map | 로봇 구성·URDF 해시·버전별 관절 순서와 원본 이름/부호/스케일/보정값 |

## 계약 의미

- 모르는 일반 값은 `null`, 결과 분류 미확인은 `UNKNOWN`입니다. CSV 빈 값은 `null`,
  JSON 객체·배열은 JSON 문자열로 읽습니다. JSON 원본 구간은 시작 포함, 끝 제외입니다.
- `VERIFIED_LOG`에는 허용된 원본 경로·버전·라이선스·SHA-256이 필요합니다. `EVIDENCE_ONLY`는
  보고서·영상 근거에 사용합니다. 인간 원본은 `UNKNOWN / human_measured / UNKNOWN`을 사용합니다.
- 승인된 행동 ID는 영문 소문자 snake_case를 사용합니다. 의미·목적·물체·접촉 조건을 문서화하고
  원본 라벨은 별칭으로 보존합니다. 별칭은 새 행동 정체성을 뜻하지 않습니다.
  승인한 ID의 의미는 고정하고, 의미가 바뀌면 새 ID와 대응 이력을 발급합니다.
- G1 관절 ID는 URDF 관절명과 연결된 소문자 snake_case입니다. 매핑은 로봇 구성 및 원본 스트림별로
  고정합니다. `joint_ids_in_order`는 관측 가능한 매핑의 순서를 선언합니다.
  원본 값을 `sign * scale_to_rad * source_position + offset_rad`로 변환합니다.
  누락 채널은 null과 유효성으로 표시하고 물리 joint limit, 단위·프레임·quaternion 규약을 별도 기록합니다.
  실제 G1 관절 목록은 검증된 URDF·로봇 구성 검토 후 등록합니다.
- `validate_pair`는 두 매니페스트의 대응 키·출처·구성과 선언된 증거를 검사합니다. 검토자가 증거의
  진위와 대응 실행 일치 여부를 확인합니다. `team-run`으로 옮기는 A단계 기록은 필드 변환 없이 검증할 수 있습니다.

## 검증과 전환

```bash
uv run --locked python - <<'PYTHON'
import json
from pathlib import Path
from motion_contracts.validation import validate
record = json.loads(Path("examples/action-entry.json").read_text())
validate("action-entry", record)
PYTHON
```

1. 팀원 3이 소비자별 정적 스키마·동작 검증과 유효/무효 예제 검토를 요청합니다.
2. 호환 추가는 새 minor, 기존 해석·필수 필드 변경은 호환성 파괴 버전으로 계획합니다.
   PR에는 변경표, 영향 소비자, 마이그레이션 예시와 롤백 방법을 넣습니다.
3. 승인 후 버전 태그와 commit SHA를 기록합니다. 소비 저장소는 승인 파일 또는 패키지의 정확한
   버전·SHA를 고정하고 합성 및 허용된 실측 회귀를 별도 검증합니다.
4. 팀원 4의 기존 계약 파일과 이전 run을 보존합니다. 중앙 계약으로 참조를 전환하는 변경은
   승인 후 각 소비 저장소의 별도 PR에서 진행합니다. 문제 발생 시 해당 PR을 되돌려 이전 고정을 사용합니다.
