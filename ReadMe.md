<div align="center">

# CAVI AI

### Cross-Border Financial Intelligence for Cambodia and Vietnam

**A conversational AI platform designed to make Cambodia–Vietnam investment information more accessible, understandable, and actionable.**

[![Python](https://img.shields.io/badge/Python-Backend-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Rasa](https://img.shields.io/badge/Conversational_AI-Rasa-5A17EE)](https://rasa.com/)
[![Flask](https://img.shields.io/badge/API-Flask-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Product](https://img.shields.io/badge/Product-Fintech%20AI-14B8A6)]()

</div>

---

## Overview

**CAVI AI** is a proposed financial intelligence platform focused on the Cambodia–Vietnam corridor. It is designed to help investors and other users explore cross-border investment topics through natural-language conversations, with a modular architecture that can evolve alongside product, data, and regulatory requirements.

The platform brings together a conversational interface, an API layer, and Rasa-powered dialogue orchestration. This structure provides a foundation for guided financial inquiries, country-specific information workflows, and future integrations with trusted financial and market-data sources.

CAVI AI's product direction is to make complex financial information easier to navigate across markets, languages, and user needs—while keeping responses transparent about their sources, limitations, and appropriate use.

## The Opportunity

Cross-border investment decisions can require users to navigate different markets, financial terminology, languages, data sources, and business environments. CAVI AI is being designed to reduce that friction by providing a single conversational entry point for Cambodia–Vietnam financial information.

### Product objectives

- **Improve accessibility:** Make financial and investment information easier to explore using natural language.
- **Support cross-border discovery:** Organize information relevant to Cambodia and Vietnam in one conversational experience.
- **Enable modular growth:** Keep the interface, API, conversation logic, and future data integrations separable.
- **Build toward trust:** Design for clear explanations, reliable sources, privacy, and appropriate safeguards.
- **Prepare for multilingual interaction:** Support a product direction that can serve users across language preferences as language capabilities are implemented and validated.

## Product Capabilities

The capabilities available in a deployment depend on its configured flows, actions, API routes, and connected data sources.

| Capability area                         | Product direction                                                                                               |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Conversational financial assistant      | Guide users through financial questions and structured conversations.                                           |
| Cambodia–Vietnam investment information | Support discovery of relevant cross-border topics and market information.                                       |
| API-based integration                   | Connect the chat experience with conversational services and application logic.                                 |
| Modular conversation workflows          | Add and maintain use cases through configurable flows and custom actions.                                       |
| Multilingual experience                 | Provide a foundation for language-aware interactions as supported language workflows are integrated and tested. |
| Extensible data layer                   | Enable future connections to verified market, economic, and financial information providers.                    |

The table describes the product scope and direction; it does not imply that every capability or external integration is already live.

## System Architecture

CAVI AI is organized around modular components so the user experience, API layer, conversational orchestration, and application-specific logic can evolve independently.

```mermaid
flowchart TD
    U[Investor / User] <--> UI[Web Chat Interface]
    UI <--> API[Flask API Layer]
    API <--> RASA[Rasa Conversation Server]
    RASA <--> FLOW[Flows, Domain and Dialogue Configuration]
    RASA <--> ACT[Custom Action Server]
    ACT <--> SVC[Application Services]
    SVC <--> DATA[Trusted Financial and Market Data Sources]
```

### Request lifecycle

1. **User interaction:** A user submits a financial or investment-related question through the chat interface.
2. **API handling:** The Flask layer receives the request and forwards it to the conversational backend.
3. **Intent and flow orchestration:** Rasa processes the message and selects the relevant conversational path.
4. **Business logic:** Custom actions perform the application-specific operations configured for that workflow.
5. **Information retrieval:** Where implemented, application services can retrieve or validate information through connected data sources.
6. **Response delivery:** The resulting response is returned to the interface for the user.

The diagram represents the intended modular architecture. Actual data-source connections, operational controls, and production deployment arrangements must be confirmed against the deployed implementation.

## Technology Stack

| Technology | Role                                                         |
| ---------- | ------------------------------------------------------------ |
| Python     | Backend application development                              |
| Rasa       | Conversational orchestration, flows, and dialogue management |
| Flask      | HTTP API and application integration layer                   |
| YAML       | Conversation and service configuration                       |
| pytest     | Automated testing                                            |
| uv         | Python dependency and command management where configured    |

## Repository Structure

```text
ai-chatbot-financial/
├── actions/          # Custom Rasa actions
├── data/
│   └── flows/        # Conversation flow definitions
├── db/               # Database-related project resources
├── domain/           # Domain and configuration resources
├── e2e_tests/        # End-to-end tests
├── flaskapi/         # Flask API application
├── models/           # Trained Rasa model artifacts
├── tests/            # Automated tests
├── config.yml        # Rasa model configuration
├── credentials.yml   # Channel credentials
├── endpoints.yml     # Rasa endpoint configuration
├── requirements.txt  # Python dependencies
├── Makefile          # Common development commands
└── README.md         # Project documentation
```

This structure reflects the repository layout; individual components and available commands may vary as the implementation evolves.

## Getting Started

### Prerequisites

- Git
- A Python version compatible with the project's dependencies
- The Rasa distribution and version required by this repository
- `uv` if using the repository's uv-based workflow
- Required environment variables, service credentials, and licenses for the selected deployment

**Version compatibility matters.** Review `requirements.txt`, the project's environment files, and the installed Rasa version before installing dependencies. Do not mix incompatible Rasa Pro and Rasa Open Source packages in the same environment.

### 1. Clone the repository

```bash
git clone https://github.com/ngetchansakada-hub/ai-chatbot-financial.git
cd ai-chatbot-financial
```

### 2. Configure the environment

Use the dependency manager and lockfile provided by the current repository. If a compatible `uv` project and lockfile are present:

```bash
uv sync
```

Otherwise, follow the repository's supported installation process for `requirements.txt` and the selected Rasa version. Configure required environment variables and service endpoints before starting the application.

### 3. Validate and train the assistant

From the repository root, using the project's configured environment:

```bash
uv run rasa data validate
uv run rasa train
```

These commands assume the installed Rasa distribution supports the shown CLI options.

## Running the Services

The exact commands depend on the entry points and endpoint configuration in the current checkout. The following illustrates the expected service separation; confirm each command against the installed Rasa version and the project's files before use.

**Rasa conversation server**

```bash
uv run rasa run --port 5005 --credentials credentials.yml
```

**Custom action server**

```bash
uv run rasa run actions
```

**Flask API**

Start the Flask application using its actual entry point in `flaskapi/` and the environment settings required by the project. For example, if the application exposes a compatible `app.py` entry point:

```bash
python app.py
```

Run each required service in a separate terminal. Configure the frontend to use the correct API URL for the environment in which it is running.

## Testing and Validation

Run the test target defined by the repository:

```bash
make test
```

For the financial-model test file, if present:

```bash
python -m pytest tests/test_financial_model.py -q
```

Validate conversation data before training:

```bash
uv run rasa data validate
```

Test coverage should expand alongside the product to include API behavior, conversation flows, input validation, error handling, data-source failures, access control, and end-to-end scenarios. Tests that depend on external services require those services and their environment variables to be configured.

## Security, Privacy, and Responsible Financial Information

Trust is a core requirement for a financial product. Production deployment should be supported by controls appropriate to the data handled, integrations enabled, and jurisdictions in scope.

Key areas to address include:

- **Secrets management:** Keep API keys, credentials, and tokens out of source control. Use environment-based configuration or a managed secrets solution.
- **Data protection:** Minimize the collection and retention of personal and financial data, and apply appropriate access controls and encryption.
- **Input and API security:** Validate requests server-side, apply authentication and authorization where required, and protect endpoints against abuse.
- **Information quality:** Prefer authoritative, traceable sources for financial information and communicate data freshness and limitations.
- **Human accountability:** Avoid presenting generated content as guaranteed financial advice. Provide appropriate disclosures and escalation paths.
- **Transaction safeguards:** Any future transaction-related integration requires explicit authorization, strong verification, confirmation, auditability, and appropriate operational controls.
- **Regulatory review:** Assess applicable requirements in Cambodia and Vietnam before offering regulated services or handling sensitive financial activities.

These are product and deployment requirements, not assertions that every control or certification is already in place. Do not commit real customer data, banking credentials, or other secrets to the repository.

## Development Roadmap

Potential workstreams for the product include:

- Expand and validate Cambodia–Vietnam investment conversation flows.
- Strengthen English, Khmer, and Vietnamese language workflows.
- Integrate verified financial, economic, and market-data sources where licensing permits.
- Improve API documentation, observability, logging, and operational monitoring.
- Expand automated tests, security review, and deployment automation.
- Define production-readiness criteria for privacy, reliability, data quality, and applicable regulatory obligations.

Roadmap items are forward-looking and should be updated as milestones are completed.

## Project Status

CAVI AI is being developed as a fintech product proposal with a modular software foundation. The current capabilities should be evaluated against the implementation in this repository and the configuration of each deployment. Production readiness depends on completed integrations, testing, security controls, operational processes, and applicable regulatory review.

## Disclaimer

CAVI AI is intended to support access to financial and investment information. Unless explicitly implemented, verified, and appropriately authorized, it should not be assumed to provide regulated financial services, personalized investment advice, execute transactions, or connect to live banking systems. Users should independently verify important information and consult qualified professionals when appropriate.

## Repository

[github.com/ngetchansakada-hub/ai-chatbot-financial](https://github.com/ngetchansakada-hub/ai-chatbot-financial)

---

<div align="center">

**CAVI AI — Connecting financial information across Cambodia and Vietnam.**

</div>
