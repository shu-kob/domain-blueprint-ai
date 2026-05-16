# ADDE — AI-Driven Design Explorer

DDD × TDD × Spec-DD を体現する次世代 AI 駆動開発支援ツール (MVP)。

React Flow で描く決定論的な UML（ユースケース / クラス / シーケンス）と、右ペインの AI チャットによる自然言語操作。設計が確定したら DDD レイヤード構造のコードと TDD テストを一括生成します。

仕様書: [.spec/spec.md](.spec/spec.md)

## モノレポ構成

```
.
├── backend/      # FastAPI + SQLAlchemy + PostgreSQL
├── frontend/     # Vite + React 18 + React Flow + TypeScript
├── docker-compose.yml
└── .spec/        # 仕様
```

## ローカル起動 (MVP)

### 1. PostgreSQL を起動

```bash
docker compose up -d db
```

### 2. バックエンド

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
python -m app.seed             # サンプル図面を投入
uvicorn app.main:app --reload  # http://localhost:8000
```

### 3. フロントエンド

```bash
cd frontend
npm install
npm run dev  # http://localhost:5173
```

## API ドキュメント

`http://localhost:8000/docs` (Swagger UI)

## 環境変数

`backend/.env.example` を `.env` にコピーして利用。MVP では Vertex AI / BigQuery はモック実装で代替します (`AI_PROVIDER=mock`)。

## テスト

```bash
cd backend && pytest
```
