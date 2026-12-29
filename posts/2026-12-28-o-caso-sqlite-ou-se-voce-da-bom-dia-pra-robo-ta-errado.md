---
title: "O Caso SQLite ou Se você dá bom dia pra robô, tá errado!"
date: 2026-12-28
updated: 2026-12-28
category: "IA & Agentes"
tags: ["SQLite", "Agentes de IA", "Testes Automatizados", "C", "Domínio Público"]
summary: "Após a 3.54.1, última versão 100% humana, a enxurrada de bugs gerados por IA levou o SQLite a usar agentes sob supervisão rigorosa: 156 mil linhas de C, 92 milhões de linhas de testes e só três mantenedores ativos."
published: true
cover: "images/capa_2026-12-28-o-caso-sqlite-ou-se-voce-da-bom-dia-pra-robo-ta-errado.png"
---

# O Caso SQLite ou Se você dá bom dia pra robô, tá errado!

## Contexto

A entrevista do criador e mantenedor do SQLite, o Dr. Hipp, me fez conhecer muito mais a respeito do projeto e de seus números, e não tinha noção do quão difundido ele é: está em celulares, relógios, TV, aviões. Estar em um contexto em que a aplicação não podia depender do servidor fez Hipp criar uma simbiose entre aplicação e seus dados que somam 1 trilhão de bancos SQLite ativos, pelas contas do time.

A manchete foi "Agora vai ter código com ia, tem jeito não.", acompanhada de um "...Mas aqui não é bagunça!!". 

## O caso em números

Em entrevista de dezembro de 2026, o criador do SQLite, D. Richard Hipp, revelou que a versão 3.54.1 (outubro) foi a última escrita 100% por humanos; a 3.55.0 (dezembro) já incluiu código assistido por agentes. O motivo foi uma enxurrada de relatórios de bug gerados por IA a partir de outubro: o volume saltou de 3–4 para 10, 20 e até mais de 40 por dia (muitos triviais ou falsos).

- **Escala e equipe mínima:** apesar da presença em celulares, navegadores e no Airbus A350, o projeto tem apenas 6 committers, dos quais 3 são ativos (com a maior parte dos bugs indo para Hipp e Dan Kennedy).
- **A base sólida:** Criado em 29 de maio de 2000 para controle de avarias de um destróier (USS Oscar Austin), é uma biblioteca em C sem servidor, com cerca de 860 KB compilada, em domínio público (com declarações assinadas guardadas em cofre à prova de fogo) e com suporte prometido até 2050.
- **A salvação nos testes:** Inspirado no padrão aeronáutico DO-178B, Hipp dedicou um ano de jornadas de 60 horas semanais para atingir 100% de cobertura MC/DC. Hoje, cerca de 156 mil linhas de C são checadas por 92 milhões de linhas de teste/scripts (~590 para 1), que rodam em cerca de 30 segundos numa regressão completa de cobertura, nas máquinas da Hwaci.
- **Contra-ataque com IA:** A equipe usa agentes (como o Claude) em servidores isolados para propor patches curtos (1–2 linhas de código e 30–40 de testes), conseguindo dar vazão a cerca de 20 bugs por dia — mas sempre sob supervisão humana rigorosa e mantendo o estilo original.
- **A filosofia:** Enquanto o Vale do Silício prega “move fast and break things”, Hipp quer que o SQLite seja como água quente na torneira: invisível, confiável e funcionando toda vez que você precisa.

## "Sob supervisão rigorosa, eles são muito, muito úteis."

Durante o ano o Dr. Richard Hipp começou lidando com a proliferação de bugs registrados, e partindo daí teve várias percepções muito boas. Os agentes são bons em encontrar vulnerabilidades, mesmo muitas delas falsos positivos, mas também são bons em escrever testes para evitar que novos apareçam. Isso vem, claro, da metodologia de trabalho adotada. As contas são de cerca de 156 mil linhas de produção em C checadas por 92 milhões de linhas de código, scripts e dados de teste — cerca de 590 para 1, embora Hipp ressalve que boa parte disso é dado, não código executável.

Outra percepção é que a supervisão desses agentes é fundamental, ele mesmo diz: "Nós tentamos deixá-los correr sem supervisão; isso não funcionou bem".

Privacidade e cuidado com os dados é fundamental. Por lá os agentes são executados em servidores virtuais descartáveis, sem senhas, dados de clientes ou código proprietário.

E claro, sua suposição "...de que o código feito por agente é de domínio público" — Hipp admite que é um terreno jurídico ainda não testado, enquanto o domínio público do projeto é blindado por declarações assinadas guardadas em cofre à prova de fogo.

Os agentes são projetados para nos engajar, sempre dispostos a escrever o próximo recurso do seu projeto, não exatamente nos ajudar, é uma ferramenta peculiar, criada com técnicas e recursos que geram muito debate. Ainda estamos aprendendo o quanto usar. Há muito código por aí com o famoso "cheiro de IA" excessivo, mas uma coisa é certa: supervisão e critério na utilização não são opcionais.

## "Não dá para dizer qual parte foi escrita por nós e qual pelos agentes; se dá, não fizemos direito" — Richard Hipp

Tratar o agente como interlocutor — dar bom dia, delegar sem checar — em vez de ferramenta sob supervisão abre espaço para dependência, raciocínio frouxo e uma sujeira danada.

## Referências

- [The Last Human Release of SQLite — HackerNoon](https://hackernoon.com/the-last-human-release-of-sqlite)
- [A história do SQLite e por que ele se rendeu à IA — Vida em 8 Bits](https://vidaem8bits.com/blog/a-historia-do-sqlite-e-por-que-ele-se-rendeu-a-ia/)
- [SQLite 3.55.0 ends the database's entirely human-written run — The Register](https://www.theregister.com/databases/2026/12/08/sqlite-3550-ends-the-databases-entirely-human-written-run/5315367)
