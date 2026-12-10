# Leitura de Balança

Programa desktop que **lê o peso de balanças em rede TCP** e grava automaticamente em arquivo de saída, pronto para ser consumido por outro sistema.

## Funcionalidades

- **Leitura contínua via socket TCP** em thread dedicada, com parsing do protocolo ASCII (delimitador `\r\n`), filtragem dos dígitos e deduplicação de leituras repetidas
- **Interface gráfica** (Tkinter) com IP, porta, pasta de saída e intervalo de gravação configuráveis em tempo de execução
- Persistência da configuração em `config.json`
- Scripts `.bat` para rodar sem instalar nada
- Gravação em arquivo de peso com timestamp
- Executável `.exe` gerado com PyInstaller (versões CLI e com interface)

## Stack

| Camada | Tecnologias |
| --- | --- |
| Linguagem | Python 3 |
| Interface | Tkinter |
| Comunicação | Socket TCP, threads |
| Configuração | JSON |
| Distribuição | PyInstaller |

## Como rodar

Versão com interface:

```sh
python balanca_interface/balanca_interface.py
```

Versões em linha de comando (com `.bat` pronto):

```sh
balanca01/balanca01.bat
balanca02/balanca02.bat
```

## Estrutura

```
balanca_interface/   versão com interface gráfica (config.json)
balanca01/           versão CLI + script .bat
balanca02/           versão CLI + script .bat + ícone
```
