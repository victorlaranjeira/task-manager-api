# Task Manager API

API REST para gerenciamento de tarefas construída com **Django 5** + **Django REST Framework**.  
Projeto prático da Aula 09 — Backend Frameworks · Prof. Wendell Oliveira de Araújo.

---

## Como rodar

```bash
# 1. Clone / descompacte e entre na pasta
cd task_manager_api

# 2. Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows PowerShell

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute as migrações
python manage.py migrate

# 5. (Opcional) Crie superusuário para o Admin
python manage.py createsuperuser

# 6. Suba o servidor
python manage.py runserver
```

- API navegável: `http://127.0.0.1:8000/api/`
- Admin Django: `http://127.0.0.1:8000/admin/`

### Rodar os testes

```bash
python manage.py test tasks --verbosity=2
# → 16 testes, 0 falhas
```

---

## Endpoints disponíveis

### Categorias `/api/categories/`

| Método | URL | Descrição | Status |
|--------|-----|-----------|--------|
| GET | `/api/categories/` | Lista todas | 200 |
| POST | `/api/categories/` | Cria | 201 |
| GET | `/api/categories/{id}/` | Detalha | 200 |
| PUT | `/api/categories/{id}/` | Atualiza (total) | 200 |
| PATCH | `/api/categories/{id}/` | Atualiza (parcial) | 200 |
| DELETE | `/api/categories/{id}/` | Remove | 204 |

### Tarefas `/api/tasks/`

| Método | URL | Descrição | Status |
|--------|-----|-----------|--------|
| GET | `/api/tasks/` | Lista todas | 200 |
| POST | `/api/tasks/` | Cria | 201 |
| GET | `/api/tasks/{id}/` | Detalha | 200 |
| PUT | `/api/tasks/{id}/` | Atualiza (total) | 200 |
| PATCH | `/api/tasks/{id}/` | Atualiza (parcial) | 200 |
| DELETE | `/api/tasks/{id}/` | Remove | 204 |
| POST | `/api/tasks/{id}/concluir/` | Marca como concluída | 200 |
| GET | `/api/tasks/atrasadas/` | Tarefas não concluídas > 7 dias | 200 |

**Query params:**

| Param | Exemplo | Descrição |
|-------|---------|-----------|
| `search` | `?search=django` | Busca em título e descrição |
| `ordering` | `?ordering=-created_at` | Ordena (prefixo `-` = decrescente) |
| `priority` | `?priority=HIGH` | Filtra por prioridade (LOW / MED / HIGH) |
| `is_done` | `?is_done=true` | Filtra por status |
| `category` | `?category=1` | Filtra por id de categoria |
| `page` | `?page=2` | Paginação (10 itens/página) |

---

## Exemplos de payload JSON

### Criar categoria

```http
POST /api/categories/
Content-Type: application/json

{ "name": "Trabalho" }
```

**Resposta 201:**
```json
{ "id": 1, "name": "Trabalho", "task_count": 0 }
```

---

### Criar tarefa

```http
POST /api/tasks/
Content-Type: application/json

{
  "title": "Estudar DRF",
  "description": "Ver ViewSets e Routers",
  "priority": "HIGH",
  "is_done": false,
  "category": 1
}
```

**Resposta 201:**
```json
{
  "id": 1,
  "title": "Estudar DRF",
  "description": "Ver ViewSets e Routers",
  "priority": "HIGH",
  "is_done": false,
  "category": 1,
  "category_name": "Trabalho",
  "created_at": "2026-05-15T10:00:00-03:00",
  "updated_at": "2026-05-15T10:00:00-03:00"
}
```

---

### Atualização parcial (PATCH)

```http
PATCH /api/tasks/1/
Content-Type: application/json

{ "is_done": true }
```

**Resposta 200:** objeto completo atualizado.

---

### Marcar como concluída (action)

```http
POST /api/tasks/1/concluir/
```

**Resposta 200:**
```json
{ "status": "tarefa concluída", "id": 1 }
```

---

### Tarefas atrasadas

```http
GET /api/tasks/atrasadas/
```

**Resposta 200:**
```json
{
  "count": 2,
  "results": [
    {
      "id": 3,
      "title": "Tarefa esquecida",
      "priority": "MED",
      "is_done": false,
      "category_name": null,
      "created_at": "2026-05-01T08:00:00-03:00"
    }
  ]
}
```

---

### Erros de validação — 400 Bad Request

**Título muito curto:**
```json
{ "title": ["O título deve ter ao menos 3 caracteres."] }
```

**Limite de tarefas HIGH:**
```json
{
  "priority": [
    "Não é possível criar uma tarefa de prioridade HIGH: já existem 3 ou mais tarefas de alta prioridade não concluídas."
  ]
}
```

**HIGH + is_done=true simultaneamente:**
```json
{ "non_field_errors": ["Tarefa de alta prioridade não pode já vir como concluída."] }
```

---

## Códigos de status

| Código | Significado | Quando ocorre |
|--------|-------------|---------------|
| 200 | OK | GET, PUT, PATCH com sucesso |
| 201 | Created | POST criou um novo recurso |
| 204 | No Content | DELETE bem-sucedido |
| 400 | Bad Request | Dados inválidos / validação falhou |
| 404 | Not Found | ID não existe |
| 500 | Server Error | Erro interno no código Python |

---

## Desafios implementados (pág. 27 do slide)

| # | Desafio | Onde |
|---|---------|------|
| 01 | Model `Category(id, name)` + `ForeignKey` em `Task` + `category_name` no serializer | `models.py`, `serializers.py` |
| 02 | `@action atrasadas` — `is_done=False` e `created_at` > 7 dias | `views.py` |
| 03 | Bloqueia 4ª tarefa `HIGH` não concluída com `ValidationError` | `serializers.py › validate()` |
| 04 | Este README | `README.md` |

---

## Estrutura do projeto

```
task_manager_api/
├── venv/
├── core/                  ← configurações do projeto
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tasks/                 ← app principal
│   ├── migrations/
│   ├── admin.py
│   ├── models.py          # Category + Task
│   ├── serializers.py     # validações de negócio
│   ├── views.py           # ViewSets + @actions
│   ├── urls.py            # Router DRF
│   └── tests.py           # 16 testes automatizados
├── manage.py
├── requirements.txt
└── README.md
```
