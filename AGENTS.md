# motion-contracts 작업 지침

- 담당은 팀원 3 관리, 전원 검토입니다. README와 [시작 프롬프트](docs/START_PROMPT.md)를 확인합니다.
- [팀 규칙](https://github.com/humanoid-motion-lab/.github/blob/main/CONTRIBUTING.md), [데이터 정책](https://github.com/humanoid-motion-lab/.github/blob/main/docs/DATA_POLICY.md)과 담당 Issue 범위를 적용합니다.
- 원본, 토큰, 개인정보와 재배포 제한 자료는 승인된 경로에 보관합니다. 합성 입력은 SYNTHETIC_FIXTURE로 표시합니다.
- 실행 결과에 입력 버전·해시, 코드 SHA, 설정, 재현 명령, 제한과 인계 대상을 기록합니다.
- 변경 후 `uv run --locked ruff check .`와 `uv run --locked pytest`를 실행합니다.
