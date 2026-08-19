import random
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch, Ellipse, Polygon
from matplotlib.transforms import Affine2D
from IPython.display import clear_output

# ----------------------- CONFIG -----------------------
ALT_GOL = 2.4
POS_X = {"esquerda": -1.9, "meio": 0, "direita": 1.9}


# ----------------------- DESENHO -----------------------
def desenhar_gramado(ax):
    faixas = 10
    lf = 6.0 / faixas
    for i in range(faixas):
        x0 = -3 + i * lf
        cor = "#2e7d32" if i % 2 == 0 else "#33861c"
        ax.add_patch(Rectangle((x0, 0), lf, 6, color=cor, zorder=0))
    ax.add_patch(Circle((0, 0.15), 0.06, color="white", zorder=1))


def desenhar_gol(ax):
    ax.add_patch(Rectangle((-2.6, 0), 0.08, ALT_GOL, color="white", zorder=2))
    ax.add_patch(Rectangle((2.52, 0), 0.08, ALT_GOL, color="white", zorder=2))
    ax.add_patch(Rectangle((-2.6, ALT_GOL), 5.2, 0.08, color="white", zorder=2))
    for x in np.linspace(-2.55, 2.55, 14):
        ax.plot([x, x], [0, ALT_GOL], color="white", lw=0.4, alpha=0.35, zorder=1)
    for y in np.linspace(0, ALT_GOL, 7):
        ax.plot([-2.55, 2.55], [y, y], color="white", lw=0.4, alpha=0.35, zorder=1)


def desenhar_sombra(ax, x, y, alongamento=1.0, alpha=0.28):
    """Sombra elíptica no chão, que estica quando o goleiro voa para o lado."""
    largura = 0.5 * alongamento
    ax.add_patch(Ellipse((x, 0.05), largura, 0.12, color="black", alpha=alpha, zorder=1))


def _rot_transform(ax, cx, cy, angulo_graus):
    return Affine2D().rotate_deg_around(cx, cy, angulo_graus) + ax.transData


def desenhar_goleiro(ax, x, altura=0.0, direcao=0, esticado=0.0, fase=0.0):
    """
    x, altura      : posição do quadril (centro do corpo)
    direcao        : -1 (esquerda), 0 (centro), 1 (direita)
    esticado       : 0 -> 1, quanto o goleiro já se esticou no voo
    fase           : 0 -> 1, progresso do movimento (usado p/ flexão das pernas
                     e ângulo de inclinação do corpo)
    """
    cor_uniforme = "#ffca28"
    cor_pele = "#ffe0b2"
    cor_luva = "#e53935"
    cor_shorts = "#263238"
    cor_meia = "#212121"

    y_quadril = 0.55 + altura

    # Ângulo do corpo: ereto quando parado, deitado na direção do voo quando esticado
    angulo_corpo = direcao * esticado * 65  # graus
    trans = _rot_transform(ax, x, y_quadril, angulo_corpo)

    # Sombra some/estica conforme o goleiro sai do chão
    desenhar_sombra(ax, x + direcao * esticado * 0.5, 0,
                     alongamento=1.0 + esticado * 1.8,
                     alpha=max(0.05, 0.28 - esticado * 0.22))

    # ---- pernas ----
    # perna de impulso (a que fica atrás, flexionada, "empurrando" o chão)
    flex = 0.35 * (1 - fase) if esticado < 0.15 else 0.15
    px1 = x - direcao * 0.10
    py1 = y_quadril - 0.05
    px2 = x - direcao * (0.15 + flex * 0.5)
    py2 = y_quadril - 0.42 - flex * 0.05
    perna_tras = ax.plot([px1, px2], [py1, py2], color=cor_meia, lw=9,
                          solid_capstyle="round", zorder=3)[0]
    perna_tras.set_transform(trans)

    # perna da frente (estendida na direção do salto)
    qx1 = x + direcao * 0.08
    qy1 = y_quadril - 0.05
    qx2 = x + direcao * (0.30 + esticado * 0.35)
    qy2 = y_quadril - 0.35 - esticado * 0.1
    perna_frente = ax.plot([qx1, qx2], [qy1, qy2], color=cor_meia, lw=9,
                            solid_capstyle="round", zorder=4)[0]
    perna_frente.set_transform(trans)

    # chuteiras (pequenas cunhas nas pontas das pernas)
    for (px, py) in [(px2, py2), (qx2, qy2)]:
        chuteira = ax.plot([px - 0.06, px + 0.09], [py, py], color="#fdd835",
                            lw=5, solid_capstyle="round", zorder=4)[0]
        chuteira.set_transform(trans)

    # ---- tronco ----
    tronco = FancyBboxPatch((x - 0.20, y_quadril), 0.40, 0.55,
                             boxstyle="round,pad=0.02", color=cor_uniforme, zorder=5)
    tronco.set_transform(trans)
    ax.add_patch(tronco)

    # número nas costas (detalhe simples)
    numero = ax.text(x, y_quadril + 0.27, "1", color="#8d6e63", fontsize=8,
                      ha="center", va="center", fontweight="bold", zorder=6)
    numero.set_transform(trans)

    # ---- cabeça ----
    cabeca_y = y_quadril + 0.72
    cabeca = Circle((x, cabeca_y), 0.16, color=cor_pele, zorder=6)
    cabeca.set_transform(trans)
    ax.add_patch(cabeca)
    # cabelo/boné simples
    bone = ax.plot([x - 0.14, x + 0.14], [cabeca_y + 0.10, cabeca_y + 0.10],
                    color="#5d4037", lw=6, solid_capstyle="round", zorder=6)[0]
    bone.set_transform(trans)

    # ---- braços com luvas, esticando na direção do mergulho ----
    ombro_y = y_quadril + 0.50
    # braço de defesa (o que vai em direção à bola)
    bx1, by1 = x, ombro_y
    bx2 = x + direcao * (0.55 + esticado * 0.55)
    by2 = ombro_y + esticado * 0.15
    if direcao == 0:
        by2 = ombro_y + 0.45  # mãos para cima quando bola vai no meio
    braco_defesa = ax.plot([bx1, bx2], [by1, by2], color=cor_uniforme, lw=8,
                            solid_capstyle="round", zorder=5)[0]
    braco_defesa.set_transform(trans)
    luva_defesa = Circle((bx2, by2), 0.10, color=cor_luva, ec="white", lw=1, zorder=7)
    luva_defesa.set_transform(trans)
    ax.add_patch(luva_defesa)

    # braço de equilíbrio (para o lado oposto)
    cx2 = x - direcao * (0.30 + esticado * 0.1)
    cy2 = ombro_y - 0.15 - esticado * 0.1
    braco_equilibrio = ax.plot([bx1, cx2], [by1, cy2], color=cor_uniforme, lw=8,
                                solid_capstyle="round", zorder=4)[0]
    braco_equilibrio.set_transform(trans)
    luva_equilibrio = Circle((cx2, cy2), 0.09, color=cor_luva, ec="white", lw=1, zorder=6)
    luva_equilibrio.set_transform(trans)
    ax.add_patch(luva_equilibrio)

    # calção por cima da junção do quadril (fica por cima das pernas)
    calcao = FancyBboxPatch((x - 0.17, y_quadril - 0.12), 0.34, 0.18,
                             boxstyle="round,pad=0.01", color=cor_shorts, zorder=4)
    calcao.set_transform(trans)
    ax.add_patch(calcao)


def desenhar_bola(ax, pos, raio=0.13, rotacao=0, rastro=None):
    # rastro de movimento (motion blur) atrás da bola
    if rastro:
        n = len(rastro)
        for i, p in enumerate(rastro):
            alpha = 0.10 * (i + 1) / n
            r = raio * (0.55 + 0.4 * (i + 1) / n)
            ax.add_patch(Circle(p, r, color="white", alpha=alpha, zorder=5, lw=0))

    ax.add_patch(Circle(pos, raio, color="white", ec="black", lw=1.2, zorder=6))
    # gomos simples para dar sensação de giro
    ang = np.radians(rotacao)
    for off in (0, 120, 240):
        a = ang + np.radians(off)
        x1 = pos[0] + raio * 0.55 * np.cos(a)
        y1 = pos[1] + raio * 0.55 * np.sin(a)
        ax.add_patch(Circle((x1, y1), raio * 0.22, color="#212121", zorder=7))


def desenhar_confete(ax, n=40):
    cores = ["#ff1744", "#ffea00", "#00e676", "#2979ff", "#ff9100"]
    for _ in range(n):
        x = random.uniform(-3, 3)
        y = random.uniform(2.5, 6)
        ax.add_patch(Rectangle((x, y), 0.08, 0.14,
                                color=random.choice(cores), angle=random.uniform(0, 360), zorder=8))


def desenhar_x_vermelho(ax, x, y, tamanho=0.35):
    ax.plot([x - tamanho, x + tamanho], [y - tamanho, y + tamanho], color="#ff1744", lw=6, zorder=9)
    ax.plot([x - tamanho, x + tamanho], [y + tamanho, y - tamanho], color="#ff1744", lw=6, zorder=9)


def desenhar_placar(ax, saldo, msg="", cor_msg="white"):
    ax.text(-2.9, 5.7, f"⭐ {saldo} pts", fontsize=13, color="#ffd600",
             fontweight="bold", ha="left")
    if msg:
        ax.text(0, 5.7, msg, fontsize=15, color=cor_msg, fontweight="bold", ha="center")


def novo_frame(shake=0):
    fig, ax = plt.subplots(figsize=(6, 5.2))
    fig.patch.set_facecolor("#1b5e20")
    ax.set_facecolor("#1b5e20")
    dx = random.uniform(-shake, shake)
    dy = random.uniform(-shake, shake)
    ax.set_xlim(-3 + dx, 3 + dx)
    ax.set_ylim(0 + dy, 6 + dy)
    return fig, ax


def mostrar(fig, ax, pausa=0.05):
    ax.axis("off")
    plt.tight_layout(pad=0)
    clear_output(wait=True)
    plt.show()
    time.sleep(pausa)
    plt.close(fig)


# ----------------------- ANIMAÇÃO -----------------------
def animar_chute(saldo, chute, defesa):
    x0, y0 = 0, 0.3
    xf, yf = POS_X[chute], ALT_GOL - 0.35
    gk_x = POS_X[defesa]
    gk_dir = 0 if defesa == "meio" else (1 if POS_X[defesa] > 0 else -1)

    n_frames = 16
    historico_bola = []
    rotacao_bola = 0

    for i in range(1, n_frames + 1):
        t = i / n_frames
        t_bola = 1 - (1 - t) ** 2          # a bola desacelera visualmente no fim
        x = x0 + (xf - x0) * t_bola
        y = y0 + (yf - y0) * t_bola
        rotacao_bola += 40  # giro contínuo da bola

        # goleiro só começa a reagir um pouco depois do chute (tempo de reação)
        t_gk = max(0.0, (t - 0.12) / 0.88)
        t_gk = min(t_gk, 1.0)
        t_gk_suave = t_gk * t_gk * (3 - 2 * t_gk)  # smoothstep: salto mais natural

        # arco de salto: sobe e desce como uma parábola, não linear
        gk_altura = 0.62 * 4 * t_gk_suave * (1 - t_gk_suave) if gk_dir != 0 else 0.35 * np.sin(t_gk_suave * np.pi)
        gk_esticado = t_gk_suave

        historico_bola.append((x, y))
        if len(historico_bola) > 4:
            historico_bola.pop(0)

        fig, ax = novo_frame()
        desenhar_gramado(ax)
        desenhar_gol(ax)
        desenhar_goleiro(ax, gk_x, gk_altura, gk_dir, gk_esticado, fase=t_gk_suave)
        desenhar_bola(ax, (x, y), rotacao=rotacao_bola, rastro=historico_bola[:-1])
        desenhar_placar(ax, saldo, "⚽ Chutando... ⚽", "#ffeb3b")
        mostrar(fig, ax, pausa=0.032)

    # pequena suspensão antes do resultado (tensão) — goleiro no auge do voo
    fig, ax = novo_frame()
    desenhar_gramado(ax); desenhar_gol(ax)
    gk_altura_pico = 0.62 if gk_dir != 0 else 0.35
    desenhar_goleiro(ax, gk_x, gk_altura_pico, gk_dir, 1, fase=1)
    desenhar_bola(ax, (xf, yf), rotacao=rotacao_bola)
    desenhar_placar(ax, saldo, "...", "white")
    mostrar(fig, ax, pausa=0.5)

    return gk_x, gk_dir, xf, yf


def mostrar_resultado(saldo, gol, xf, yf, gk_x, gk_dir):
    # o goleiro cai um pouco (perde altura) ao aterrissar quando não defende
    altura_final = 0.30 if gk_dir != 0 else 0.20

    fig, ax = novo_frame(shake=0.04 if not gol else 0)
    desenhar_gramado(ax); desenhar_gol(ax)
    desenhar_goleiro(ax, gk_x, altura_final, gk_dir, 1, fase=1)
    desenhar_bola(ax, (xf, yf))

    if gol:
        desenhar_confete(ax, n=45)
        desenhar_placar(ax, saldo, "⚽ GOOOOOL! ⚽", "#00e676")
                else:
        desenhar_x_vermelho(ax, xf, yf)
        desenhar_placar(ax, saldo, "🧤 DEFESA!", "#ff1744")

    mostrar(fig, ax, pausa=1.4)



# ----------------------- JOGO -----------------------
def jogar_penalti():
    pontos = 500
    lados = ["esquerda", "meio", "direita"]

    fig, ax = novo_frame()
    desenhar_gramado(ax)
    desenhar_gol(ax)
    desenhar_goleiro(ax, 0)
    desenhar_bola(ax, (0, 0.3))
    desenhar_placar(ax, pontos, "⚽ PÊNALTIS ⚽", "#ffeb3b")
    mostrar(fig, ax, pausa=1.2)

    while pontos > 0:
        print(f"⭐ Pontos atuais: {pontos}")

        escolha = input("Para onde chutar? (1/2/3): ").strip()
        if escolha not in ["1", "2", "3"]:
            print("Opção inválida. Escolha 1, 2 ou 3.")
            continue

        chute = lados[int(escolha) - 1]
        defesa = random.choice(lados)

        gk_x, gk_dir, xf, yf = animar_chute(pontos, chute, defesa)

        gol = chute != defesa
        if gol:
            pontos += 100
        else:
            pontos -= 100

        mostrar_resultado(pontos, gol, xf, yf, gk_x, gk_dir)

        print(f"Você chutou: {chute.upper()} | Goleiro pulou: {defesa.upper()}")
        print(f"⭐ Pontos atuais: {pontos}\n")

        if pontos <= 0:
            print("Fim de jogo! Você ficou sem pontos.")
            break

        continuar = input("Quer jogar de novo? (s/n): ").strip().lower()
        if continuar != "s":
            print(f"\nVocê terminou com {pontos} pontos. Até a próxima!")
            break


if __name__ == "__main__":
    jogar_penalti()
