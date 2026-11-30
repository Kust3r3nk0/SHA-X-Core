# SHA-X-Core

**Cryptographic Core Implementation of SHA-X**  
**A companion repository to [SHA-X](https://github.com/Kust3r3nk0/SHA-X)**

[Русская версия](#русская-версия) · [English version](#english-version)

> **Project:** SHA-X-Core  
> **Parent project:** SHA-X  
> **Target digest:** 1024 bits (128 bytes)  
> **Word size:** 64 bits  
> **Input block:** 1024 bits  
> **Proposed state:** 2048 bits  
> **Status:** Research scaffold — no finalized permutation or production implementation

SHA-X-Core is the dedicated implementation repository for the cryptographic core of SHA-X. It will contain the reference implementation, state and permutation logic, test vectors, correctness tests, cryptanalysis experiments and performance benchmarks.

The algorithm is not complete. The permutation \(P_X\), round function, constants and final security parameters have not yet been defined. This repository must not be interpreted as a claim that a working or secure hash function already exists.

---

# Русская версия

## 1. Назначение

**SHA-X-Core** — отдельный репозиторий для разработки программного ядра проекта SHA-X.

Основной репозиторий SHA-X хранит общую концепцию, требования и нормативную математическую спецификацию. SHA-X-Core предназначен для реализации этой спецификации и проверки поведения алгоритма на практике.

## 2. Зафиксированные параметры проекта

| Параметр | Значение | Статус |
|---|---:|---|
| Название алгоритма | SHA-X | Зафиксировано |
| Целевая длина дайджеста | 1024 бита | Зафиксировано |
| Размер машинного слова | 64 бита | Зафиксировано |
| Размер входного блока | 1024 бита | Зафиксировано |
| Размер внутреннего состояния | 2048 бит | Предлагается |
| Количество слов состояния | 32 × 64 бита | Предлагается |
| Конструкция | Sponge-подобная | Исследовательский кандидат |
| Перестановка \(P_X\) | Не определена | В разработке |

## 3. Границы ответственности

**В SHA-X-Core входят:**

- реализация операций над 64-битными словами;
- представление и преобразование внутреннего состояния;
- реализация перестановки \(P_X\) после её утверждения;
- обработка блоков, поглощение и выдача результата;
- сериализация и кодирование;
- тесты корректности и граничных случаев;
- тестовые векторы;
- статистические эксперименты и криптоаналитические инструменты;
- бенчмарки и профилирование.

**В основном SHA-X остаются:**

- общая концепция и цели проекта;
- решения по архитектуре и безопасности;
- нормативная математическая спецификация;
- журнал изменений алгоритма;
- документация по применению в распределённых системах.

## 4. Архитектура на текущем этапе

В исследованиях рассматривается кандидатное 2048-битное состояние из 32 слов по 64 бита. Один из изучаемых вариантов делит его на 1024-битные области rate и capacity, но само состояние и это разделение ещё не утверждены.

Целевая длина дайджеста — 1024 бита. Поглощение сообщения, финализация и извлечение дайджеста **не определены**. Нельзя считать, что результатом автоматически становятся первые 16 слов итогового состояния.

Исследовательские материалы:
- [Сравнение SPN, ARX и Feistel](docs/PERMUTATION-DESIGN.md)
- [Два архитектурных кандидата P_X-1 и P_X-2](docs/PERMUTATION-CANDIDATES.md)

Перестановка \\(P_X\\), её параметры и режим хеширования пока не утверждены. До их определения нельзя выпускать совместимую реализацию или заявлять криптографическую стойкость.

## 5. Принципы реализации

1. **Specification-first:** код должен соответствовать утверждённой спецификации, а не подменять её.
2. **Determinism:** одинаковый вход и профиль должны давать одинаковый результат на всех поддерживаемых платформах.
3. **No undefined behavior:** переполнения, сдвиги и преобразования типов должны иметь явно заданную семантику.
4. **Testability:** каждое преобразование должно иметь проверяемые тесты.
5. **Reproducibility:** тестовые векторы и результаты экспериментов должны быть воспроизводимыми.
6. **Security transparency:** найденные слабости и ограничения документируются, а не скрываются.
7. **No premature deployment:** ядро не предназначено для защиты реальных активов до независимого криптоанализа и аудита.

## 6. Планируемая структура

\`\`\`text
SHA-X-Core/
├── README.md
├── docs/
│   ├── CORE-ARCHITECTURE.md
│   ├── DEVELOPMENT-PLAN.md
│   ├── PERMUTATION-DESIGN.md
│   ├── PERMUTATION-CANDIDATES.md
│   └── SPONGE-SECURITY-OPTIONS.md
├── src/                 # будет добавлен после выбора языка и утверждения API
├── tests/               # модульные и интеграционные тесты
├── test-vectors/        # опубликованные контрольные векторы
├── benchmarks/          # воспроизводимые измерения
└── research/
    ├── sbox_metrics.py          # свойства S-box, не всего алгоритма
    ├── p_x1_linear_diffusion.py # ранняя проверка линейного слоя P_X-1
    └── candidate_roundtrip.py   # проверка обратимости двух кандидатов
\`\`\`

Каталоги исходного кода и тестов будут добавлены вместе с выбранным языком реализации и первой проверяемой версией математического ядра. Пустые заглушки не должны создавать впечатление готовой реализации.

## 7. Связанные материалы

- [Основной проект SHA-X](https://github.com/Kust3r3nk0/SHA-X)
- [Математическая спецификация SHA-X](https://github.com/Kust3r3nk0/SHA-X/blob/main/docs/SHA-X-SPECIFICATION.md)
- [Исследование архитектур перестановки](docs/PERMUTATION-DESIGN.md)
- [Кандидаты P_X-1 и P_X-2](docs/PERMUTATION-CANDIDATES.md)
- [Параметры sponge и уровни стойкости](docs/SPONGE-SECURITY-OPTIONS.md)

## 8. Текущий статус

- [x] Создан отдельный публичный репозиторий ядра.
- [x] Зафиксирована связь с основным проектом SHA-X.
- [x] Определены границы ответственности.
- [x] Подготовлены исследовательские шаблоны P_X-1 (SPN) и P_X-2 (ARX-Feistel).
- [x] Добавлены воспроизводимые Python-проверки компонентов и обратных преобразований.
- [x] Сравнены generic-оценки стойкости для нескольких sponge-профилей.
- [ ] Выбран и полностью проанализирован вариант \\(P_X\\).
- [ ] Утверждён нормативный профиль SHA-X.
- [ ] Подготовлена эталонная реализация.
- [ ] Добавлены тестовые векторы.
- [ ] Проведён независимый криптоанализ.

---

# English version


## Rust prototype

The repository now contains an initial Rust crate scaffold:

- `Word64`: explicit 64-bit XOR, wrapping addition and rotation operations;
- `Block1024`: fixed-size 128-byte input block with provisional big-endian parsing;
- `State2048`: storage for the proposed 32-word state;
- integration tests for the low-level primitives.

This is **not yet SHA-X hashing**. There is deliberately no `hash()` function and no invented permutation. Big-endian parsing is a provisional implementation convention, not a frozen algorithm rule.

### Build and test

Requires a stable Rust toolchain.

```bash
cargo fmt --check
cargo test
cargo clippy --all-targets --all-features -- -D warnings
```

## 1. Purpose

**SHA-X-Core** is the dedicated repository for the software core of the SHA-X project.

The main SHA-X repository contains the project concept, requirements and normative mathematical specification. SHA-X-Core is responsible for implementing that specification and validating the algorithm in practice.

## 2. Current project parameters

| Parameter | Value | Status |
|---|---:|---|
| Algorithm name | SHA-X | Confirmed |
| Target digest size | 1024 bits | Confirmed |
| Machine word size | 64 bits | Confirmed |
| Input block size | 1024 bits | Confirmed |
| Internal state width | 2048 bits | Proposed |
| State words | 32 × 64 bits | Proposed |
| Construction | Sponge-like | Research candidate |
| Permutation \(P_X\) | Undefined | Not yet designed |

## 3. Responsibility boundaries

**SHA-X-Core owns:**

- implementation of 64-bit word operations;
- internal-state representation and transformation;
- implementation of permutation \(P_X\) after approval;
- block processing, absorption and output extraction;
- serialization and encoding;
- correctness and boundary tests;
- test vectors;
- statistical experiments and cryptanalysis tooling;
- benchmarks and profiling.

**The main SHA-X repository owns:**

- overall project concept and objectives;
- architecture and security decisions;
- normative mathematical specification;
- algorithm change log;
- distributed-systems application documentation.

## 4. Current architecture

Research currently considers a candidate 2048-bit state consisting of 32 64-bit words. One explored profile divides it into 1024-bit rate and capacity portions, but neither the state width nor this split has been approved.

The target digest is 1024 bits. Message absorption, finalization and digest extraction are **not defined**. The digest must not be assumed to equal the first 16 words of the final state.

Permutation research:
- [SPN, ARX and Feistel design study](docs/PERMUTATION-DESIGN.md)
- [Two P_X-1 and P_X-2 candidate architectures](docs/PERMUTATION-CANDIDATES.md)

The permutation \\(P_X\\), its parameters and the hash mode remain unapproved. No interoperable implementation or cryptographic security claim is possible before they are fully specified.

## 5. Implementation principles

1. **Specification-first:** code must implement the approved specification, not silently replace it.
2. **Determinism:** identical inputs and profiles must produce identical outputs on all supported platforms.
3. **No undefined behavior:** overflow, shifts and type conversions must have explicit semantics.
4. **Testability:** every transformation must have verifiable tests.
5. **Reproducibility:** test vectors and experimental results must be reproducible.
6. **Security transparency:** weaknesses and limitations must be documented.
7. **No premature deployment:** the core is not suitable for protecting real assets before independent cryptanalysis and audit.

## 6. Planned repository layout

\`\`\`text
SHA-X-Core/
├── README.md
├── docs/
│   ├── CORE-ARCHITECTURE.md
│   ├── DEVELOPMENT-PLAN.md
│   ├── PERMUTATION-DESIGN.md
│   ├── PERMUTATION-CANDIDATES.md
│   └── SPONGE-SECURITY-OPTIONS.md
├── src/                 # add after language and API approval
├── tests/               # unit and integration tests
├── test-vectors/        # published known-answer vectors
├── benchmarks/          # reproducible performance measurements
└── research/            # experimental scripts and results
\`\`\`

Source and test directories will be introduced together with the selected implementation language and the first testable version of the mathematical core. Empty placeholders must not imply that an implementation is complete.

## 7. Related resources

- [Main SHA-X project](https://github.com/Kust3r3nk0/SHA-X)
- [SHA-X mathematical specification](https://github.com/Kust3r3nk0/SHA-X/blob/main/docs/SHA-X-SPECIFICATION.md)
- [Permutation architecture study](docs/PERMUTATION-DESIGN.md)
- [P_X-1 and P_X-2 candidate designs](docs/PERMUTATION-CANDIDATES.md)
- [Sponge security and parameter options](docs/SPONGE-SECURITY-OPTIONS.md)

## 8. Current status

- [x] Separate public core repository created.
- [x] Link to the main SHA-X project documented.
- [x] Responsibility boundaries defined.
- [x] Research templates prepared for P_X-1 (SPN) and P_X-2 (ARX-Feistel).
- [x] Reproducible Python checks added for components and inverse transformations.
- [x] Generic security bounds compared for multiple sponge profiles.
- [ ] Select and fully analyze a \\(P_X\\) candidate.
- [ ] Approve the normative SHA-X profile.
- [ ] Reference implementation prepared.
- [ ] Test vectors added.
- [ ] Independent cryptanalysis completed.

---

## Disclaimer

SHA-X-Core is an experimental software-development project. It does not currently contain a finalized cryptographic hash implementation and makes no security guarantees.
