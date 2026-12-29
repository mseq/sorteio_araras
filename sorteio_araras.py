import json
import random
import pandas as pd
import tabulate
from datetime import datetime, timedelta

### Global Variables ###########################################################
ANO = 2027
FERIADOS = {
    "feriados_nacionais": [
        # { "data_inicio": "2027-01-01", "data_fim": "2027-01-01", "nome": "Confraternização Universal", "familia": "" },
        { "data_inicio": "2027-02-08", "data_fim": "2027-02-10", "nome": "Carnaval", "familia": "Madalena" },
        { "data_inicio": "2027-03-26", "data_fim": "2027-03-28", "nome": "Semana Santa", "familia": "Suely" },
        { "data_inicio": "2027-04-21", "data_fim": "2027-04-21", "nome": "Tiradentes", "familia": "Carlos" },
        # { "data_inicio": "2027-05-01", "data_fim": "2027-05-01", "nome": "Dia do Trabalho", "familia": "" }, # Sábado, sem combinação com outro feriado
        { "data_inicio": "2027-09-07", "data_fim": "2027-09-07", "nome": "Independência do Brasil", "familia": "" },
        { "data_inicio": "2027-10-12", "data_fim": "2027-10-12", "nome": "Nossa Senhora Aparecida", "familia": "" },
        { "data_inicio": "2027-11-02", "data_fim": "2027-11-02", "nome": "Finados", "familia": "Maria" },
        { "data_inicio": "2027-11-15", "data_fim": "2027-11-15", "nome": "Proclamação da República", "familia": "" },
        # { "data_inicio": "2027-11-20", "data_fim": "2027-11-20", "nome": "Dia Nacional de Zumbi e da Consciência Negra", "familia": "" }, # Sábado, sem combinação com outro feriado
        # { "data_inicio": "2027-12-24", "data_fim": "2027-12-25", "nome": "Natal", "familia": "" }, # Sábado, sem combinação com outro feriado
        { "data_inicio": "2027-12-31", "data_fim": "2028-01-01", "nome": "Ano Novo", "familia": "Suely" }
    ],
    "feriados_regionais": [
        { "data_inicio": "2027-04-23", "data_fim": "2027-04-23", "nome": "Dia de São Jorge", "familia": "Carlos" },
        { "data_inicio": "2027-05-27", "data_fim": "2027-05-27", "nome": "Corpus Christi", "familia": "" }
    ]
}
FAMILIAS = [
    "Maria", "Madalena", "Carlos", "Suely"
]

### Custom Exceptions #########################################################

class MissingBusinessRule(Exception):
    pass

### Functions #################################################################

def rand_familia(list_familias):
    if len(list_familias) == 1:
        return list_familias[0]
    else:
        return random.choice(list_familias)

def rand_feriados(list_feriados):
    if len(list_feriados) == 1:
        return list_feriados[0]
    else:
        return random.choice(list_feriados)

def get_fds_mais_proximo(feriado):
    dt_inicio = datetime.strptime(feriado["data_inicio"], "%Y-%m-%d")
    dt_fim = datetime.strptime(feriado["data_fim"], "%Y-%m-%d")

    dt_inicio_weekday = dt_inicio.weekday()
    dt_fim_weekday = dt_fim.weekday()

    # Segunda-feira = 0, Terça-feira = 1, ..., Domingo = 6
    #   Se o feriado começa entre sexta e segunda, o fim de semana é da data do sábado, entre esse range de dias
    if dt_inicio_weekday == 4:
        dt_fds = dt_inicio + timedelta(days=1)
    elif dt_inicio_weekday == 5:
        dt_fds = dt_inicio
    elif dt_inicio_weekday == 6:
        dt_fds = dt_inicio - timedelta(days=1)
    elif dt_inicio_weekday == 0:
        dt_fds = dt_inicio - timedelta(days=2)

    #   Se o feriado termina entre 6a e segunda, o fim de semana é da data do sábado, entre esse range de dias
    elif dt_fim_weekday == 4:
        dt_fds = dt_fim + timedelta(days=1)
    elif dt_fim_weekday == 5:
        dt_fds = dt_fim
    elif dt_fim_weekday == 6:
        dt_fds = dt_fim - timedelta(days=1)
    elif dt_fim_weekday == 0:
        dt_fds = dt_fim - timedelta(days=2)


    #   Se o feriado começa na terça calcula o sábado anterior e se começa na quinta calcula o sábado posterior
    elif dt_inicio_weekday == 1:
        dt_fds = dt_inicio - timedelta(days=3)
    elif dt_inicio_weekday == 3:
        dt_fds = dt_inicio + timedelta(days=2)

    #   Se o feriado termina na quinta calcula o sábado posterior e se termina na terça calcula o sábado anterior
    elif dt_fim_weekday == 3:
        dt_fds = dt_fim + timedelta(days=2)
    elif dt_fim_weekday == 1:
        dt_fds = dt_fim - timedelta(days=3)

    #   Se o feriado começa na quarta, considera o sábado posterior
    elif dt_inicio_weekday == 2:
        # dt_fds = random.choice([dt_inicio - timedelta(days=4), dt_inicio + timedelta(days=3)])
        dt_fds = dt_inicio + timedelta(days=3)

    #   Se o feriado termina na quarta, considera o sábado anterior
    elif dt_fim_weekday == 2:
        # dt_fds = random.choice([dt_fim - timedelta(days=4), dt_fim + timedelta(days=3)])
        dt_fds = dt_fim - timedelta(days=4)

    else:
        raise MissingBusinessRule(f"Regra de negócio não implementada para data de início {feriado['data_inicio']} no dia da semana {dt_inicio.strftime('%A')}, nem na data de fim {feriado['data_fim']} no dia da semana {dt_fim.strftime('%A')}")

    return dt_fds


def sortear_fins_de_semana(list_feriados_fds, max_tentativas=10000):
    """Sorteia os sábados livres do ano. Garante que a mesma família não caia em
    fins de semana consecutivos (inclusive em relação aos fins de semana de feriados)
    e que a diferença de fins de semana entre as famílias seja de no máximo 1."""
    fmt = "%Y-%m-%d"
    fds_travados = {x["fim_de_semana"]: x["familia"] for x in list_feriados_fds}
    sabados = []
    day = datetime.strptime(f"{ANO}-01-01", fmt)
    while day <= datetime.strptime(f"{ANO}-12-31", fmt):
        if day.weekday() == 5:
            sabados.append(day)
        day += timedelta(days=1)
    for _ in range(max_tentativas):
        resultado = []
        last_familia = None
        list_familias = FAMILIAS.copy()
        for day in sabados:
            chave = day.strftime(fmt)
            if chave in fds_travados:
                last_familia = fds_travados[chave]
                continue
            if len(list_familias) == 0:
                list_familias = FAMILIAS.copy()
            proxima_travada = fds_travados.get((day + timedelta(days=7)).strftime(fmt))
            proibidas = {last_familia, proxima_travada}
            candidatas = [f for f in list_familias if f not in proibidas] or [f for f in FAMILIAS if f not in proibidas]
            familia = random.choice(candidatas)
            if familia in list_familias:
                list_familias.remove(familia)
            last_familia = familia
            resultado.append(
                {
                    "feriado": False,
                    "nome_feriado": None,
                    "dia_da_semana_inicio": None,
                    "dia_da_semana_fim": None,
                    "familia": familia,
                    "fim_de_semana": chave,
                    "semana_ano": day.strftime("%W")
                }
            )
        if sorteio_valido(list_feriados_fds + resultado):
            return resultado
    raise Exception("Não foi possível gerar um sorteio válido")

def sorteio_valido(list_fds):
    fds_por_data = {x["fim_de_semana"]: x["familia"] for x in list_fds}
    datas = sorted(fds_por_data)
    for anterior, atual in zip(datas, datas[1:]):
        dias = (datetime.strptime(atual, "%Y-%m-%d") - datetime.strptime(anterior, "%Y-%m-%d")).days
        if dias == 7 and fds_por_data[anterior] == fds_por_data[atual]:
            return False
    qtd = [sum(1 for x in list_fds if x["familia"] == f) for f in FAMILIAS]
    return max(qtd) - min(qtd) <= 1

### Main ######################################################################

def main():
    # list_feriados é uma lista que junta os feriados nacionais e regionais
    list_feriados = FERIADOS["feriados_nacionais"].copy()
    list_feriados.extend(FERIADOS["feriados_regionais"].copy())
    list_feriados = sorted(list_feriados, key=lambda x: x["data_inicio"])

    # list_familias é uma lista temporária pra armazenar as famílias que ainda não foram sorteadas
    list_familias = FAMILIAS.copy()

    # list_sorteio_fds é a lista que armazena os sorteios dos fins de semana
    list_sorteio_fds = []

    # Começamos pelos feriados, que já tem famílias associadas
    for feriado in list_feriados:
        if feriado.get("familia"):
            day = get_fds_mais_proximo(feriado)
            list_sorteio_fds.append(
                {
                    "feriado": True,
                    "nome_feriado": feriado["nome"],
                    "dia_da_semana_inicio": datetime.strptime(feriado["data_inicio"], "%Y-%m-%d").strftime("%A"),
                    "dia_da_semana_fim": datetime.strptime(feriado["data_fim"], "%Y-%m-%d").strftime("%A"),
                    "familia": feriado["familia"],
                    "fim_de_semana": datetime.strftime(day, "%Y-%m-%d"),
                    "semana_ano": datetime.strftime(day, "%W")
                }
            )

    if list_sorteio_fds:
        sorted_list = sorted(list_sorteio_fds, key=lambda x: x["fim_de_semana"])
        df = pd.DataFrame(sorted_list)

        print("Feriados fixos:")
        print(tabulate.tabulate(df, headers='keys', tablefmt='psql'))

        print("\nTotais:")
        df_summary = df.groupby(["familia"]).size().reset_index(name="qtd_feriados")
        print(tabulate.tabulate(df_summary, headers='keys', tablefmt='psql'))
        print("\n")


    # Começamos o sorteio sorteando os feriados, e então associado às famílias, travando os finsd e semana
    last_familia = None
    for feriado in list_feriados:
        if feriado.get("familia"):
            continue

        if len(list_familias) == 0:
            list_familias = FAMILIAS.copy()

        familia = rand_familia(list_familias)

        # Diminui a chance de sortear a mesma família em feriados consecutivos
        if last_familia == familia:
            familia = rand_familia(list_familias)
        else:
            last_familia = familia

        list_familias.remove(familia)

        day = get_fds_mais_proximo(feriado)

        list_sorteio_fds.append(
            {
                "feriado": True,
                "nome_feriado": feriado["nome"],
                "dia_da_semana_inicio": datetime.strptime(feriado["data_inicio"], "%Y-%m-%d").strftime("%A"),
                "dia_da_semana_fim": datetime.strptime(feriado["data_fim"], "%Y-%m-%d").strftime("%A"),
                "familia": familia,
                "fim_de_semana": datetime.strftime(day, "%Y-%m-%d"),
                "semana_ano": datetime.strftime(day, "%W")
            }
        )

    sorted_list = sorted(list_sorteio_fds, key=lambda x: x["fim_de_semana"])
    df = pd.DataFrame(sorted_list)

    print("Feriados sorteados:")
    print(tabulate.tabulate(df, headers='keys', tablefmt='psql'))

    print("\nTotais:")
    df_summary = df.groupby(["familia"]).size().reset_index(name="qtd_feriados")
    print(tabulate.tabulate(df_summary, headers='keys', tablefmt='psql'))
    print("\n")

    # Sorteia os fins de semana que não foram travados por feriados (nunca repete a família em sábados seguidos)
    list_sorteio_fds.extend(sortear_fins_de_semana(list_sorteio_fds))

    # Por fim, mostramos no console o resultado do sorteio
    sorted_list = sorted(list_sorteio_fds, key=lambda x: x["fim_de_semana"])
    
    df = pd.DataFrame(sorted_list)

    print("Fins de semana sorteados:")
    print(tabulate.tabulate(df, headers='keys', tablefmt='psql'))
    print("\nTotais:")
    # print(df["familia"].value_counts())
    df_summary = df.groupby(["familia"]).size().reset_index(name="qtd_fds")
    print(tabulate.tabulate(df_summary, headers='keys', tablefmt='psql'))

    # Gera .CSV com os resultados, para distribuição às famílias
    df.to_csv(f"sorteio_araras-{str(ANO)}.csv", index=False)

if __name__ == "__main__":
    main()