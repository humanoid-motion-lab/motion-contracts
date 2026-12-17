# 공통 모션 데이터 계약

검토용 **v0.1.0 DRAFT**입니다. 계약과 검증기를 독립적으로 검토할 수 있습니다.

담당은 **팀원 3 관리, 전원 검토**입니다. 스키마·행동 ID·G1 관절 매핑를 관리합니다.

## 시작하기

Organization 초대 수락과 저장소 접근 확인 후 실행합니다.

```bash
gh auth status
gh repo clone humanoid-motion-lab/motion-contracts
cd motion-contracts
```

WSL2 Ubuntu 또는 Linux x86-64에서 Git, GitHub CLI, uv를 사용합니다. Python 3.12는 uv가 선택합니다.

```bash
uv sync --locked
uv run --locked ruff check .
uv run --locked pytest
```

[시작 프롬프트](docs/START_PROMPT.md)를 저장소 루트의 Codex에 전달합니다. 첫 Issue는 **C01 — 공통 계약 v0.1.0 DRAFT 교차 검토**로 준비합니다.

[계약 목록·버전·이관 계획](docs/WORKFLOW.md) · [검증 예제](examples/)

[팀 온보딩](https://github.com/humanoid-motion-lab/.github/blob/main/docs/ONBOARDING.md) · [협업 규칙](https://github.com/humanoid-motion-lab/.github/blob/main/CONTRIBUTING.md) · [인수인계](https://github.com/humanoid-motion-lab/.github/blob/main/docs/HANDOFF.md)
