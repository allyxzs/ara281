<p align="center"><img src="assets/demo.gif" alt="ARA 281 Alunos Conectados em ação" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 281" width="96"></p>

# ARA 281 · Alunos Conectados

> **O mural da turma que responde primeiro quem está esperando há mais tempo.**
> Turmas, dúvidas e projetos entre estudantes — local, privado, sem nuvem.

Família **2xx Comunicação & Comunidades** · Python (só biblioteca padrão) ·
servidor apenas em `127.0.0.1:2810`.

## O que faz

- **Mural de dúvidas priorizado**: dúvidas abertas e sem resposta sobem para o
  topo, ordenadas por urgência — ninguém fica esquecido no fim da fila.
- **Projetos com risco de prazo**: progresso × dias restantes viram risco
  alto/médio/baixo, para a turma reagir antes do atraso.
- **Participação por turma**: índice de dúvidas + projetos por aluno, para
  enxergar qual turma está engajada e qual precisa de incentivo.
- **Temas em destaque**: gráfico de dúvidas por tema mostra onde a turma
  mais trava (na demo, Matemática lidera).
- Segredos que aparecerem em títulos (token, senha, Bearer…) são
  **mascarados** na saída, nunca ecoados por inteiro.

## Demo (saída real, determinística e offline)

```console
$ ./bin/ara281 demo
Alunos Conectados — mural de 2026-12-16
Turmas: 3 · alunos: 85 · dúvidas: 8 (5 abertas, 3 sem resposta)
Taxa de resolução: 37.5% · projetos: 5 (2 em risco alto)

Responder primeiro (abertas, sem resposta, por urgência):
  [urgência 5] 9º A · Matemática — Bhaskara quando o delta é negativo? (Rui)
  [urgência 4] 9º B · Matemática — Frações equivalentes sem calculadora (Ana)
  [urgência 3] 1º EM · Matemática — Função afim: ler o gráfico sem decorar fórmula (Bia)
```

<p align="center"><img src="assets/print.png" alt="Mural índigo e lima do Alunos Conectados" width="820"></p>

<p align="center"><img src="assets/grafico.svg" alt="Gráfico de dúvidas por tema" width="720"></p>

## Como rodar

Requer Python 3.10+ (zero dependências).

```bash
./bin/ara281 demo                          # mural fictício
./bin/ara281 analisar exemplo/turma.json   # o seu mural, em JSON
./bin/ara281 grafico assets/grafico.svg    # gráfico determinístico
./bin/ara281 serve                         # http://127.0.0.1:2810
make check                                 # testes + demo + gráfico
```

Formato de entrada (veja `exemplo/turma.json`): objeto com `turmas`
(`nome`, `alunos`), `duvidas` (`id`, `turma`, `autor`, `tema`, `titulo`,
`resolvida`, `respostas`, `urgencia` de 1 a 5) e `projetos` (`nome`,
`turma`, `membros`, `progresso` de 0 a 100, `prazo_dias`).

## API local

| Rota | Descrição |
|---|---|
| `GET /` | página do mural (índigo/lima) |
| `GET /api/health` | `{"ok":true,"agente":"ara281","porta":2810}` |
| `GET /api/demo` | análise do mural fictício |
| `POST /api/analisar` | analisa o JSON enviado e devolve o resumo |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem o núcleo (prioridades, risco, participação, validação,
mascaramento), a determinística da demo/gráfico e o servidor
(health, página, demo e POST).

## Privacidade

Tudo roda na sua máquina: sem rede externa, sem CDN, sem telemetria e sem
contas. Nomes da demo e do exemplo são fictícios. Se um dia você ligar o
mural a algum serviço externo, o endereço e a credencial serão os que
**você** indicar — por padrão, nada sai de `127.0.0.1`.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
