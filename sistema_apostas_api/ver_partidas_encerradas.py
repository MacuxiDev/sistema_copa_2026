# ver_partidas_encerradas.py
from database import get_db
import models, schemas

def main():
    db = next(get_db())

    partidas = db.query(models.Partida).filter(
        models.Partida.status == schemas.StatusPartidaEnum.finalizada
    ).order_by(models.Partida.num_jogo.asc()).all()

    if not partidas:
        print("Nenhuma partida finalizada até o momento.")
        return

    print(f"{'Jogo':<6}{'Confronto':<35}{'Placar':<10}{'Data/Hora':<20}")
    print("-" * 71)

    for p in partidas:
        nome_a = p.selecao_a.nome if p.selecao_a else f"ID {p.id_selecao_a}"
        nome_b = p.selecao_b.nome if p.selecao_b else f"ID {p.id_selecao_b}"
        confronto = f"{nome_a} x {nome_b}"
        placar = f"{p.gols_a} x {p.gols_b}"
        data_str = p.data_hora.strftime("%d/%m/%Y %H:%M")
        print(f"{p.num_jogo:<6}{confronto:<35}{placar:<10}{data_str:<20}")

if __name__ == "__main__":
    main()