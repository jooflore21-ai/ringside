"""Perfil do usuário logado: nome e senha."""

from sqlalchemy.orm import Session

from app.core.erros import DadoInvalido, SemPermissao
from app.core.seguranca import conferir_senha, gerar_hash
from app.models import Usuario
from app.schemas.usuario import PerfilEntrada, SenhaEntrada

SENHA_ATUAL_INCORRETA = "A senha atual está incorreta."
SENHA_IGUAL = "A nova senha deve ser diferente da atual."


def atualizar_nome(sessao: Session, usuario: Usuario, dados: PerfilEntrada) -> Usuario:
    usuario.nome = dados.nome
    sessao.commit()
    return usuario


def trocar_senha(sessao: Session, usuario: Usuario, dados: SenhaEntrada) -> None:
    # 403 e não 401: o front trata 401 como sessão expirada e derrubaria a pessoa.
    if not conferir_senha(dados.senha_atual, usuario.senha_hash):
        raise SemPermissao(SENHA_ATUAL_INCORRETA)
    if dados.senha_nova == dados.senha_atual:
        raise DadoInvalido("senha_nova", SENHA_IGUAL)
    usuario.senha_hash = gerar_hash(dados.senha_nova)
    sessao.commit()
