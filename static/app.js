const formulario = document.querySelector("#formulario");
const lista = document.querySelector("#lista");
const mensagem = document.querySelector("#mensagem");
const csrf = document.querySelector("[name=csrfmiddlewaretoken]").value;

function avisar(texto, tipo = "success") {
    mensagem.textContent = texto;
    mensagem.className = `alert alert-${tipo}`;
    mensagem.hidden = false;
}

// Uma função pequena para conversar com a API.
async function api(url, opcoes = {}) {
    const resposta = await fetch(url, {
        ...opcoes,
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrf,
        },
    });

    const dados = await resposta.json().catch(() => ({}));

    if (!resposta.ok) {
        throw new Error(
            dados.erro || "Falha na requisição. Atualize a página."
        );
    }

    return dados;
}

async function carregarAlunos() {
    const alunos = await api("/api/alunos/");

    lista.replaceChildren();
    document.querySelector("#total").textContent = `${alunos.length} aluno(s)`;

    const vazio = document.querySelector("#vazio");
    vazio.textContent = "Nenhum aluno ainda. Faça o primeiro cadastro!";
    vazio.hidden = alunos.length > 0;

    alunos.forEach((aluno) => {
        const linha = document.createElement("tr");

        const colunas = {
            Nome: aluno.nome,
            Turma: aluno.turma,
            Nota: Number(aluno.nota).toFixed(2).replace(".", ","),
        };

        Object.entries(colunas).forEach(([rotulo, valor]) => {
            const celula = document.createElement("td");
            celula.dataset.label = rotulo;
            celula.textContent = valor; // Exibe nomes como texto, sem executar HTML.
            linha.appendChild(celula);
        });

        const acao = document.createElement("td");
        acao.dataset.label = "Ação";

        const botao = document.createElement("button");
        botao.textContent = "Excluir";
        botao.className = "btn btn-outline-danger btn-sm";
        botao.setAttribute("aria-label", `Excluir ${aluno.nome}`);

        botao.onclick = async () => {
            if (!confirm(`Excluir ${aluno.nome}?`)) return;

            botao.disabled = true;

            try {
                await api(`/api/alunos/${aluno.id}/`, { method: "DELETE" });
                await carregarAlunos();
                avisar("Aluno excluído.");
            } catch (erro) {
                avisar(erro.message, "danger");
            } finally {
                botao.disabled = false;
            }
        };

        acao.appendChild(botao);
        linha.appendChild(acao);
        lista.appendChild(linha);
    });
}

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault(); // Envia com JavaScript, sem recarregar a página.

    const salvar = document.querySelector("#salvar");
    salvar.disabled = true;

    const aluno = {
        nome: document.querySelector("#nome").value,
        turma: document.querySelector("#turma").value,
        nota: document.querySelector("#nota").value,
    };

    try {
        await api("/api/alunos/", {
            method: "POST",
            body: JSON.stringify(aluno),
        });

        formulario.reset();
        await carregarAlunos();
        avisar("Aluno cadastrado e salvo no SQLite!");
        document.querySelector("#nome").focus();
    } catch (erro) {
        avisar(erro.message, "danger");
    } finally {
        salvar.disabled = false;
    }
});

carregarAlunos().catch((erro) => {
    document.querySelector("#vazio").textContent =
        "Não foi possível carregar a lista. Atualize a página.";

    avisar(erro.message, "danger");
});