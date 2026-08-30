"""
Jogo: Aprendendo SE / SENÃO
----------------------------
Objetivo: ensinar a lógica condicional (if/else) de forma simples.

Como funciona:
- A cada rodada aparece um NÚMERO sorteado e uma regra de código em português:

      SE numero > 5:
          pontos = pontos + numero
      SENÃO:
          pontos = pontos - numero

- O jogador precisa prever o que o "código" vai fazer com aquele número
  e escolher o botão certo:
      [A] -> "Vai cair no SE"      (numero > 5)
      [D] -> "Vai cair no SENÃO"   (numero <= 5)

- Se acertar, ganha pontos. Se errar, perde uma vida.
- O jogo tem 10 rodadas. Ao final mostra a pontuação.

Controles:
  A -> escolher "SE"
  D -> escolher "SENÃO"
  ENTER -> avançar depois do resultado / reiniciar no fim
  ESC  -> sair
"""

import pygame
import random
import sys

# ----------------------------------------------------------------------
# Configurações gerais
# ----------------------------------------------------------------------
LARGURA, ALTURA = 800, 500
FPS = 60

COR_FUNDO = (24, 26, 38)
COR_TEXTO = (240, 240, 245)
COR_CODIGO = (120, 220, 160)
COR_DESTAQUE = (255, 210, 90)
COR_CERTO = (100, 220, 120)
COR_ERRADO = (230, 90, 90)
COR_CAIXA = (40, 44, 62)
COR_BORDA = (80, 86, 110)

TOTAL_RODADAS = 10
LIMITE = 5  # valor usado na condição "numero > 5"

# ----------------------------------------------------------------------
# Estados do jogo
# ----------------------------------------------------------------------
ESTADO_JOGANDO = "jogando"      # esperando o jogador escolher SE/SENÃO
ESTADO_RESULTADO = "resultado"  # mostrando se acertou ou errou
ESTADO_FIM = "fim"              # fim de jogo


class Jogo:
    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Aprendendo SE / SENÃO")
        self.relogio = pygame.time.Clock()

        self.fonte_grande = pygame.font.SysFont("consolas", 40, bold=True)
        self.fonte_media = pygame.font.SysFont("consolas", 28)
        self.fonte_codigo = pygame.font.SysFont("consolas", 26)
        self.fonte_pequena = pygame.font.SysFont("consolas", 20)

        self.reiniciar_jogo()

    # ------------------------------------------------------------------
    def reiniciar_jogo(self):
        self.rodada = 0
        self.pontos = 0
        self.vidas = 3
        self.estado = ESTADO_JOGANDO
        self.mensagem_resultado = ""
        self.cor_resultado = COR_TEXTO
        self.proximo_numero()

    def proximo_numero(self):
        self.rodada += 1
        self.numero_atual = random.randint(1, 10)
        # evita empatar exatamente no limite pra não confundir
        while self.numero_atual == LIMITE:
            self.numero_atual = random.randint(1, 10)

    # ------------------------------------------------------------------
    def resposta_correta(self):
        """Retorna 'SE' ou 'SENAO' de acordo com a condição real."""
        if self.numero_atual > LIMITE:
            return "SE"
        else:
            return "SENAO"

    def escolher(self, escolha):
        """escolha é 'SE' ou 'SENAO'."""
        correta = self.resposta_correta()

        if escolha == correta:
            self.pontos += 10
            self.mensagem_resultado = "Certo! O código realmente cai no " + (
                "SE" if correta == "SE" else "SENÃO"
            )
            self.cor_resultado = COR_CERTO
        else:
            self.vidas -= 1
            self.mensagem_resultado = "Errado! O código cai no " + (
                "SE" if correta == "SE" else "SENÃO"
            )
            self.cor_resultado = COR_ERRADO

        self.estado = ESTADO_RESULTADO

    def avancar(self):
        if self.vidas <= 0 or self.rodada >= TOTAL_RODADAS:
            self.estado = ESTADO_FIM
        else:
            self.proximo_numero()
            self.estado = ESTADO_JOGANDO

    # ------------------------------------------------------------------
    def desenhar_texto(self, texto, fonte, cor, x, y, centralizado=True):
        superficie = fonte.render(texto, True, cor)
        rect = superficie.get_rect()
        if centralizado:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.tela.blit(superficie, rect)
        return rect

    def desenhar_caixa_codigo(self):
        caixa_rect = pygame.Rect(150, 120, 500, 160)
        pygame.draw.rect(self.tela, COR_CAIXA, caixa_rect, border_radius=10)
        pygame.draw.rect(self.tela, COR_BORDA, caixa_rect, width=2, border_radius=10)

        linhas = [
            f"SE numero > {LIMITE}:",
            "    pontos = pontos + numero",
            "SENÃO:",
            "    pontos = pontos - numero",
        ]
        y = caixa_rect.top + 20
        for linha in linhas:
            self.desenhar_texto(
                linha, self.fonte_codigo, COR_CODIGO,
                caixa_rect.left + 20, y, centralizado=False
            )
            y += 34

    def desenhar_hud(self):
        self.desenhar_texto(
            f"Rodada {self.rodada}/{TOTAL_RODADAS}",
            self.fonte_pequena, COR_TEXTO, 20, 20, centralizado=False
        )
        self.desenhar_texto(
            f"Pontos: {self.pontos}",
            self.fonte_pequena, COR_TEXTO, LARGURA - 160, 20, centralizado=False
        )
        self.desenhar_texto(
            "Vidas: " + "❤ " * self.vidas,
            self.fonte_pequena, COR_ERRADO, LARGURA - 160, 45, centralizado=False
        )

    # ------------------------------------------------------------------
    def desenhar_estado_jogando(self):
        self.desenhar_caixa_codigo()

        self.desenhar_texto(
            "numero =", self.fonte_media, COR_TEXTO, LARGURA // 2 - 60, 340
        )
        self.desenhar_texto(
            str(self.numero_atual), self.fonte_grande, COR_DESTAQUE,
            LARGURA // 2 + 40, 340
        )

        self.desenhar_texto(
            "Para qual lado o código vai? Aperte A (SE) ou D (SENÃO)",
            self.fonte_pequena, COR_TEXTO, LARGURA // 2, 420
        )

    def desenhar_estado_resultado(self):
        self.desenhar_caixa_codigo()
        self.desenhar_texto(
            f"numero = {self.numero_atual}",
            self.fonte_media, COR_DESTAQUE, LARGURA // 2, 320
        )
        self.desenhar_texto(
            self.mensagem_resultado, self.fonte_media, self.cor_resultado,
            LARGURA // 2, 380
        )
        self.desenhar_texto(
            "Pressione ENTER para continuar",
            self.fonte_pequena, COR_TEXTO, LARGURA // 2, 430
        )

    def desenhar_estado_fim(self):
        venceu = self.vidas > 0
        titulo = "Você concluiu a fase!" if venceu else "Suas vidas acabaram!"
        cor_titulo = COR_CERTO if venceu else COR_ERRADO

        self.desenhar_texto(titulo, self.fonte_grande, cor_titulo, LARGURA // 2, 180)
        self.desenhar_texto(
            f"Pontuação final: {self.pontos}", self.fonte_media, COR_TEXTO,
            LARGURA // 2, 250
        )
        self.desenhar_texto(
            "Pressione ENTER para jogar de novo, ou ESC para sair",
            self.fonte_pequena, COR_TEXTO, LARGURA // 2, 320
        )

    # ------------------------------------------------------------------
    def desenhar(self):
        self.tela.fill(COR_FUNDO)
        self.desenhar_texto(
            "SE / SENÃO", self.fonte_media, COR_TEXTO, LARGURA // 2, 50
        )

        if self.estado == ESTADO_JOGANDO:
            self.desenhar_hud()
            self.desenhar_estado_jogando()
        elif self.estado == ESTADO_RESULTADO:
            self.desenhar_hud()
            self.desenhar_estado_resultado()
        elif self.estado == ESTADO_FIM:
            self.desenhar_estado_fim()

        pygame.display.flip()

    # ------------------------------------------------------------------
    def tratar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.sair()

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.sair()

                if self.estado == ESTADO_JOGANDO:
                    if evento.key == pygame.K_a:
                        self.escolher("SE")
                    elif evento.key == pygame.K_d:
                        self.escolher("SENAO")

                elif self.estado == ESTADO_RESULTADO:
                    if evento.key == pygame.K_RETURN:
                        self.avancar()

                elif self.estado == ESTADO_FIM:
                    if evento.key == pygame.K_RETURN:
                        self.reiniciar_jogo()

    def sair(self):
        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------
    def rodar(self):
        while True:
            self.tratar_eventos()
            self.desenhar()
            self.relogio.tick(FPS)


if __name__ == "__main__":
    jogo = Jogo()
    jogo.rodar()
