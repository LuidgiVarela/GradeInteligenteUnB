<div align="center">

# Grade Inteligente UnB

**Sua próxima grade começa antes da matrícula.**

Uma plataforma para estudantes da Universidade de Brasília pesquisarem turmas,
organizarem a semana e identificarem conflitos de horário em uma única tela.

![Status](https://img.shields.io/badge/status-em%20desenvolvimento-f59e0b?style=flat-square)
![Next.js](https://img.shields.io/badge/Next.js-14-000000?style=flat-square&logo=next.js)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-dados%20acadêmicos-4169e1?style=flat-square&logo=postgresql&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-crawler-2eAD33?style=flat-square&logo=playwright&logoColor=white)

</div>

![Construtor de grade do Grade Inteligente UnB](docs/images/grade-inteligente-builder.png)

## Sobre o Grade Inteligente

O Grade Inteligente nasceu para tornar mais simples uma etapa recorrente da vida
acadêmica na UnB: transformar uma lista de disciplinas e turmas em uma grade
semanal que realmente funciona.

Em vez de alternar entre consultas, anotações e verificações manuais, o estudante
pode pesquisar ofertas, adicionar turmas e visualizar os horários diretamente na
semana. Quando duas escolhas ocupam o mesmo período, o conflito aparece na própria
grade antes que ele vire um problema na matrícula.

> **O projeto ainda está em desenvolvimento e não possui uma versão pública.**
> A interface e o fluxo principal já estão sendo construídos, mas os dados,
> recursos e detalhes de experiência continuam em evolução.

## O que você encontra

| Área | Recursos |
| --- | --- |
| **Busca de turmas** | Pesquisa por código ou nome da disciplina, período letivo e departamento. |
| **Grade semanal** | Visualização das aulas de segunda a sábado, distribuídas por horário. |
| **Conflitos** | Identificação automática de turmas que ocupam o mesmo intervalo. |
| **Detalhes da oferta** | Turma, professor, campus, local e horários reunidos durante a escolha. |
| **Seleção persistente** | A grade montada permanece salva no navegador para continuar depois. |
| **Dados acadêmicos** | Ofertas armazenadas em uma base própria, sem consultar o SIGAA a cada busca. |

## Planejamento visual

Cada turma adicionada é posicionada automaticamente nos dias e horários
correspondentes. A visualização reúne toda a semana em um único quadro e permite
perceber rapidamente espaços livres, sequências de aulas e sobreposições.

As escolhas também aparecem em uma lista resumida, onde podem ser revisadas ou
removidas sem perder o contexto da grade.

## Dados sem depender da busca em tempo real

As informações públicas das ofertas são coletadas do SIGAA por um crawler e
organizadas em PostgreSQL. A aplicação consulta essa base própria, o que mantém a
busca rápida e evita depender da disponibilidade do sistema acadêmico durante o
planejamento.

O fluxo de atualização foi pensado para ser executado automaticamente pelo GitHub
Actions, com controle de intervalo, concorrência reduzida e tentativas em caso de
falhas temporárias.

## Tecnologia

O Grade Inteligente é construído com **Next.js**, **React**, **TypeScript**,
**Tailwind CSS** e **PostgreSQL**. A coleta de dados utiliza **Playwright** e
**Cheerio**, enquanto o **GitHub Actions** automatiza as atualizações periódicas.

## Visão de produto

Hoje o projeto está concentrado em entregar uma experiência clara para pesquisar
turmas e validar combinações de horário. A direção é evoluir para um espaço de
planejamento acadêmico que ajude o estudante a comparar alternativas antes da
matrícula, sem adicionar complexidade ao processo.

Entre os próximos passos estão o refinamento da base de ofertas, melhorias na
experiência de montagem, mais informações para comparar turmas e a publicação de
uma primeira versão acessível pela web.

---

<div align="center">

Desenvolvido por [Luidgi Varela](https://github.com/LuidgiVarela).

[Ver o repositório](https://github.com/LuidgiVarela/GradeInteligenteUnB)

</div>
