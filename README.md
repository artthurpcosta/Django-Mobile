# EscolaFlow mini

Projeto didático da disciplina de **Desenvolvimento Mobile**: uma página para
cadastrar alunos que mostra o caminho completo dos dados.

```
HTML + Bootstrap  →  JavaScript (fetch)  →  API Django  →  SQLite
```

## Requisitos

- Python 3.10 ou mais recente
- Django 5.2 (instalado pelo `requirements.txt`)

## Como rodar

```bash
# 1. Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Crie o banco de dados
python manage.py migrate

# 4. (Opcional) Crie um usuário para o painel de administração
python manage.py createsuperuser

# 5. Inicie o servidor
python manage.py runserver
```

Abra http://127.0.0.1:8000/ no navegador. O painel de administração fica em
http://127.0.0.1:8000/admin/.

## Testes

```bash
python manage.py test
```

## Estrutura

```
config/            configurações do projeto (settings.py, urls.py)
alunos/            app com o modelo Aluno, a API e os testes
  models.py        Aluno: nome, turma e nota (de 0 a 10)
  views.py         página inicial e endpoints da API
  admin.py         cadastro do Aluno no painel /admin/
  tests.py         testes da API e do admin
templates/         index.html (a página do formulário e da tabela)
static/            app.js, style.css e Bootstrap (vendor/)
```

## API

Todas as respostas são em JSON. Os erros vêm no formato `{"erro": "mensagem"}`.

| Método | Endereço              | O que faz                         | Resposta de sucesso |
|--------|-----------------------|-----------------------------------|---------------------|
| GET    | `/api/alunos/`        | Lista os alunos, mais novos antes | 200 + lista         |
| POST   | `/api/alunos/`        | Cadastra um aluno                 | 201 + `{"id": 1}`   |
| DELETE | `/api/alunos/<id>/`   | Exclui um aluno                   | 200                 |

Exemplo de corpo do POST:

```json
{ "nome": "Ana", "turma": "1º A", "nota": "9.5" }
```

O POST e o DELETE exigem o token CSRF no cabeçalho `X-CSRFToken`. A página já
envia esse token; por isso, hoje a API só pode ser usada a partir dela.

## Aviso

Este é um exemplo para rodar localmente em aula. A `SECRET_KEY` está no código
e o `DEBUG` está ligado, então não use essa configuração em produção. Use
apenas dados fictícios.
