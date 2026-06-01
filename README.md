# SatMonitor — Dashboard de Monitoramento Ambiental via Satélite
**Global Solution 2026 | Indústria Espacial — FIAP 2TSCPW**

---

## Integrantes

| Nome | RM |
|------|----|
| Emerson dos Santos Silva | RM562033 |
| Pedro Henrique Simão Soares | RM562283 |

**Turma:** 2TSCPW

---

## Problema e Objetivo

A indústria espacial gera volumes massivos de dados ambientais por meio de satélites de observação terrestre. Agências como INPE, NASA e ESA operam constelações que monitoram desmatamento, queimadas, temperatura, qualidade do ar e outros indicadores críticos para o meio ambiente.

O problema é a centralização e visualização em tempo real desses dados para apoiar tomadas de decisão por gestores ambientais, pesquisadores e órgãos de fiscalização.

O **SatMonitor** é um dashboard web que simula o monitoramento ambiental via satélite, exibindo alertas por bioma, frota de satélites ativos e indicadores críticos em uma interface acessível via browser.

---

## Relação com a Indústria Espacial

A solução simula diretamente a operação de satélites de observação terrestre — a mesma infraestrutura utilizada pelo CBERS-4A (INPE/CNSA), Landsat-9 (NASA/USGS), Aqua, Terra e Sentinel-2A (ESA) para monitorar o território brasileiro. Os dados apresentados refletem cenários reais de desmatamento na Amazônia, queimadas no Cerrado, seca na Caatinga e inundações no Pantanal, todos temas ativos de satélites operando hoje.

---

## Tecnologias Utilizadas

| Tecnologia | Uso |
|------------|-----|
| Python 3.11 | Linguagem da aplicação |
| Flask 3.0.3 | Framework web / API REST |
| HTML/CSS | Dashboard (Jinja2 templates) |
| Docker | Containerização da aplicação |
| Docker Compose | Teste local multi-serviço |
| Azure CLI | Provisionamento em nuvem |
| Azure Container Registry (ACR) | Registro da imagem Docker |
| Azure Container Instances (ACI) | Execução do container na nuvem |

---

## Justificativa: Docker vs VM

**Escolha: Docker + ACR + ACI**

A opção Docker foi escolhida porque:

1. **Portabilidade** — a imagem roda identicamente em local e na Azure sem configuração adicional
2. **Simplicidade operacional** — ACI elimina a necessidade de gerenciar SO, patches e firewall de uma VM
3. **Custo** — container ACI cobra por uso (segundos), enquanto VM é cobrada por tempo ligada
4. **Pipeline reproduzível** — `docker build → tag → push → az container create` é 100% automatizável
5. **Aplicação stateless** — dados em memória, sem necessidade de volume persistente ou banco de dados

---

## Arquitetura Cloud

```
Usuário (browser)
       │
       │  HTTP :8080
       ▼
┌─────────────────────────────────────────────┐
│  Azure Resource Group: gs-space-rg          │
│  Região: eastus2                            │
│                                             │
│  ┌──────────────────────────────────────┐   │
│  │  Azure Container Instances (ACI)     │   │
│  │  Nome: satellite-monitor             │   │
│  │  Imagem: satellite-monitor:v1        │   │
│  │  CPU: 1 vCore | RAM: 1 GB            │   │
│  │  IP Público: <gerado pela Azure>     │   │
│  │  Porta exposta: 8080                 │   │
│  └──────────────┬───────────────────────┘   │
│                 │ pull imagem               │
│  ┌──────────────▼───────────────────────┐   │
│  │  Azure Container Registry (ACR)      │   │
│  │  Nome: gsspacecr2026                 │   │
│  │  SKU: Basic                          │   │
│  │  Repositório: satellite-monitor:v1   │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘

Fluxo de build:
  Developer → docker build → docker tag → docker push → ACR
  ACR → az container create → ACI → IP público → Browser
```

---

## Estrutura do Projeto

```
gs-solution/
├── Dockerfile
├── docker-compose.yml
├── GS_Cloud_2026_Comandos.txt
├── README.md
├── screenshots/
│   ├── 01_docker_build.png
│   ├── 02_docker_run_local.png
│   ├── 03_app_local_browser.png
│   ├── 04_az_login.png
│   ├── 05_az_group_create.png
│   ├── 06_az_acr_create.png
│   ├── 07_az_acr_login.png
│   ├── 08_docker_tag_push.png
│   ├── 09_az_acr_repository.png
│   ├── 10_az_container_create.png
│   ├── 11_az_container_status.png
│   ├── 12_app_azure_browser.png
│   ├── 13_az_portal_recursos.png
│   └── 14_az_group_delete.png
└── app/
    ├── app.py
    ├── requirements.txt
    └── templates/
        └── index.html
```

---

## Endpoints da API

| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/` | Dashboard HTML |
| `GET` | `/health` | Health check da aplicação |
| `GET` | `/api/satellites` | Lista de satélites em JSON |
| `GET` | `/api/alerts` | Lista de alertas ambientais em JSON |

---

## Como Executar Localmente

### Pré-requisitos
- Docker instalado e em execução

### 1. Build da imagem

```bash
docker build -t satellite-monitor .
```

### 2. Executar container

```bash
docker run -d -p 8080:8080 --name sat-local satellite-monitor
```

### 3. Acessar no browser

```
http://localhost:8080
```

### 4. Testar API

```bash
curl http://localhost:8080/health
curl http://localhost:8080/api/satellites
curl http://localhost:8080/api/alerts
```

### 5. Parar

```bash
docker stop sat-local && docker rm sat-local
```

### Alternativa com Docker Compose

```bash
docker compose up -d
docker compose down
```

---

## Provisionamento Azure CLI (Sequência Completa)

Ver arquivo `GS_Cloud_2026_Comandos.txt` para todos os comandos com contexto e explicação.

Resumo da sequência:

```bash
# 1. Login
az login

# 2. Resource Group
az group create --name gs-space-rg --location eastus2

# 3. ACR
az acr create --resource-group gs-space-rg --name gsspacecr2026 --sku Basic --location eastus2
az acr login --name gsspacecr2026
az acr update --name gsspacecr2026 --admin-enabled true

# 4. Push da imagem
docker tag satellite-monitor gsspacecr2026.azurecr.io/satellite-monitor:v1
docker push gsspacecr2026.azurecr.io/satellite-monitor:v1

# 5. ACI
ACR_USER=$(az acr credential show --name gsspacecr2026 --query username -o tsv)
ACR_PASS=$(az acr credential show --name gsspacecr2026 --query passwords[0].value -o tsv)
az container create \
  --resource-group gs-space-rg \
  --name satellite-monitor \
  --image gsspacecr2026.azurecr.io/satellite-monitor:v1 \
  --cpu 1 --memory 1 \
  --registry-login-server gsspacecr2026.azurecr.io \
  --registry-username $ACR_USER \
  --registry-password $ACR_PASS \
  --ports 8080 \
  --ip-address Public \
  --location eastus2

# 6. Obter IP
az container show --resource-group gs-space-rg --name satellite-monitor \
  --query ipAddress.ip --output tsv

# 7. Cleanup
az group delete --name gs-space-rg --yes --no-wait
```

---

## Evidências (Screenshots)

| # | Arquivo | Descrição |
|---|---------|-----------|
| 01 | `01_docker_build.png` | Build da imagem Docker finalizado |
| 02 | `02_docker_run_local.png` | Container local em execução |
| 03 | `03_app_local_browser.png` | Dashboard no browser (localhost:8080) |
| 04 | `04_az_login.png` | Autenticação na Azure via CLI |
| 05 | `05_az_group_create.png` | Resource Group criado (eastus2) |
| 06 | `06_az_acr_create.png` | ACR criado (gsspacecr2026) |
| 07 | `07_az_acr_login.png` | Login no ACR — "Login Succeeded" |
| 08 | `08_docker_tag_push.png` | Push da imagem para o ACR |
| 09 | `09_az_acr_repository.png` | Imagem listada no repositório ACR |
| 10 | `10_az_container_create.png` | ACI criado com IP público |
| 11 | `11_az_container_status.png` | Container Running na Azure |
| 12 | `12_app_azure_browser.png` | Dashboard acessado via IP público Azure |
| 13 | `13_az_portal_recursos.png` | Portal Azure — recursos do RG |
| 14 | `14_az_group_delete.png` | Exclusão do Resource Group |

---

## Conclusão

O SatMonitor demonstra como dados orbitais podem ser centralizados e visualizados em uma plataforma web containerizada, publicada na nuvem com custo e complexidade operacional mínimos. O pipeline Docker → ACR → ACI, orquestrado 100% por Azure CLI, comprova a viabilidade de soluções da indústria espacial em infraestrutura cloud escalável, desde o teste local até a disponibilização pública com IP global.

A escolha pelo ACI em detrimento de uma VM reduz o overhead operacional e mantém o foco no que importa para soluções de monitoramento: disponibilidade imediata, reprodutibilidade e escalabilidade horizontal.
