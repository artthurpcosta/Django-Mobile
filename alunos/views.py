import json
from django import forms
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from .models import Aluno

class AlunoForm(forms.ModelForm):
    class Meta:
        model = Aluno
        fields = ["nome", "turma", "nota"]

def index(request):
    return render(request, "index.html")

@require_http_methods(["GET", "POST"])
def alunos_api(request):
    if request.method == "GET":
        alunos = Aluno.objects.values("id", "nome", "turma", "nota")
        return JsonResponse(list(alunos), safe=False)

    try:
        dados = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse(
            {"erro": "Envie um JSON válido."},
            status=400,
        )

    if not isinstance(dados, dict):
        return JsonResponse(
            {"erro": "Envie um objeto JSON."},
            status=400,
        )

    formulario = AlunoForm(dados)

    if formulario.is_valid():
        aluno = formulario.save()
        return JsonResponse({"id": aluno.id}, status=201)

    erros = [
        str(erro)
        for lista in formulario.errors.values()
        for erro in lista
    ]

    return JsonResponse(
        {"erro": " ".join(erros)},
        status=400,
    )


@require_http_methods(["DELETE"])
def excluir_api(request, pk):
    aluno = Aluno.objects.filter(pk=pk).first()

    if aluno is None:
        return JsonResponse(
            {"erro": "Aluno não encontrado."},
            status=404,
        )

    aluno.delete()
    return JsonResponse({"mensagem": "Aluno excluído."})