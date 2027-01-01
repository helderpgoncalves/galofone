# Galofone

**Reconhecimento de voz em português de Portugal, no teu próprio aparelho.**

[English](README.md) · [Resultados](docs/benchmarks.md) · [Arquitetura](docs/architecture.md) · [Dados](docs/data.md) · [Licença](#licença)

> O galo de Barcelos cantou para provar que um homem dizia a verdade. Este escreve o que foi dito.
> *Galo* + *-fone*, como em *lusófone*.

**Estado: em treino. Ainda não há nenhum modelo publicado.** O código, os testes e o ponto de partida são públicos, para que o
resultado possa ser verificado quando chegar.

## Porquê

A maioria dos modelos de voz em português é testada com português do Brasil e com pessoas a falar junto ao microfone. O Galofone
é para a forma como se fala em Portugal, numa reunião, com um só computador na mesa, e sem que o áudio saia dele.

## Modelos

| Modelo | Parte de | Parâmetros | Para quê | Estado |
|---|---|---|---|---|
| **Galo** | Cohere Transcribe 2 Nano | 456M | o texto que se guarda | em treino |
| **Pintainho** | TinyASR en-es-it-pt | 62M | texto em direto em aparelhos pequenos | planeado |

Separar as vozes não depende da língua e fica a cargo de um modelo que já existe. Ver a [arquitetura](docs/architecture.md).

## De onde partimos

Percentagem de palavras erradas (menos é melhor), antes de qualquer treino nosso:

<!-- benchmarks -->
| Teste | Modelo de partida do Galo | O professor dele |
|---|---|---|
| Parlamento, microfone perto | 3,6 | |
| Parlamento, do outro lado de uma sala medida | 9,2 | |
| Frases lidas, microfone perto | 6,3 | 3,5 |
| Frases lidas, mesa simulada | 20,7 | 11,5 |
<!-- /benchmarks -->

Os intervalos, os tipos de erro e os limites estão em [docs/benchmarks.md](docs/benchmarks.md) (em inglês). Essa página é
calculada a partir das transcrições em [`benchmarks/`](benchmarks), e os testes falham se um número não resultar delas.

## Usar o código

```bash
git clone https://github.com/helderpgoncalves/galofone && cd galofone
pip install -e .                       # contas e relatórios, sem placa gráfica
python -m unittest discover -s tests
python -m galofone.report --check      # recalcula todos os números publicados
```

## Licença

**Uso não comercial.** Código: [PolyForm Noncommercial 1.0.0](LICENSE). Pesos dos modelos, quando saírem:
[CC BY-NC-SA 4.0](LICENSE-WEIGHTS). Estudo, investigação, ensino e uso pessoal são bem-vindos; o uso comercial precisa de
[autorização escrita](https://github.com/helderpgoncalves/galofone/issues).

Por isso o Galofone tem *código disponível*, mas não é «open source» na definição da [OSI](https://opensource.org/osd).
O trabalho em que assenta mantém as suas próprias licenças: ver [NOTICE](NOTICE) e [conformidade](docs/compliance.md).

## Contribuir

O que mais ajuda são conversas em português de Portugal que tenhas o direito de partilhar. Começa por [CONTRIBUTING](CONTRIBUTING.md).
