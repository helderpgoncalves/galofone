# Galofone

**Reconhecimento de voz em português de Portugal, no teu próprio aparelho.**

[English](README.md) · [Resultados](docs/benchmarks.md) · [Arquitetura](docs/architecture.md) · [Dados](docs/data.md) · [Licença](#licença)

> O galo de Barcelos cantou para provar que um homem dizia a verdade. Este escreve o que foi dito.
> *Galo* + *-fone*, como em *lusófone*.

**Estado: em treino. Ainda não há nenhum modelo publicado.** O código, os testes e o ponto de partida são públicos, para que o
resultado possa ser verificado quando chegar.

## Porquê

O [FLEURS](https://huggingface.co/datasets/google/fleurs), um teste habitual dos modelos de voz, só tem português do Brasil, lido em voz alta. O Galofone
é para a forma como se fala em Portugal, numa reunião, com um só computador na mesa, e sem que o áudio saia dele. É esse o
objetivo: até agora foi medido com fala do parlamento e frases lidas, não com reuniões verdadeiras.

## Modelos

| Modelo | Parte de | Parâmetros | Para quê | Estado |
|---|---|---|---|---|
| **Galo** | Cohere Transcribe 2 Nano | 456M | o texto que se guarda | em treino |
| **Pintainho** | TinyASR en-es-it-pt | 62M | texto em direto em telemóveis e computadores pequenos | em treino |

Separar as vozes não depende da língua e fica a cargo de um modelo que já existe. Ver a [arquitetura](docs/architecture.md).

## Em que ponto estamos

Percentagem de palavras erradas a 1 de janeiro de 2027 (menos é melhor). **Este Galo é um modelo em desenvolvimento, não uma
versão publicada**, e treinou com fala do parlamento, o que o favorece nas duas primeiras linhas:

<!-- benchmarks -->
| Teste | Galo, em desenvolvimento | Apple Speech | Whisper large v3 turbo | Parakeet Ultra | De onde o Galo partiu |
|---|---|---|---|---|---|
| Tamanho | 335 MB | vem no sistema | 886 MB | 740 MB | 528 MB |
| Parlamento, 34 vozes novas, perto | **4,5** | 6,1 | 4,7 | 5,4 | 5,1 |
| Parlamento, 34 vozes novas, longe | **11,7** | 24,8 | 24,0 | 19,5 | 14,7 |
| Frases lidas, perto | **5,9** | 6,0 | 7,1 | 9,3 | 6,0 |
| Frases lidas, mesa simulada | **14,4** | 24,4 | 39,2 | 26,3 | 20,8 |
| Pedidos curtos, perto | **8,9** | 9,0 | 9,8 | 11,7 | 10,0 |
| Pedidos curtos, longe | **30,4** | 36,0 | 57,1 | 47,7 | 38,9 |
<!-- /benchmarks -->

Ao longe, a vantagem do Galo confirma-se contra os quatro. Ao perto, há empate com a Apple nas frases lidas e nos pedidos, e com o
Whisper nos três testes: essas diferenças podem ser acaso.

«Longe» e «mesa» são simulados a partir de gravações ao perto. A Apple foi medida num Mac, com o `SpeechTranscriber` que o iOS 26
também tem. O Pintainho ainda erra mais do que a Apple e entra na tabela quando o treino acabar.

[O que afirmamos e como se confirma](docs/claims.md) (em inglês) traz a prova de cada afirmação. Os intervalos, os tipos de erro e os limites estão em [docs/benchmarks.md](docs/benchmarks.md) (em inglês). Essa página é
calculada a partir das transcrições em [`benchmarks/`](benchmarks), e os testes falham se um número não resultar delas.

## Experimentar o programa

Em [`app/`](app/README.md) há um programa para macOS, Linux e Windows, e uma biblioteca para iPhone e Android, que até agora só
correu nos simuladores. Enquanto os nossos modelos não saem, é feito com o modelo de onde o Pintainho parte.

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
