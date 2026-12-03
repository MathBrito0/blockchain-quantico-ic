from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

print("=== CONECTANDO À IBM QUANTUM (QPU REAL) ===")

# 1. Conecta ao serviço usando a conta salva localmente (sem expor o token)
# (Certifique-se de que você já executou o setup_token.py anteriormente)
service = QiskitRuntimeService(channel="ibm_quantum_platform")

# 2. Seleciona o computador quântico real menos ocupado e operacional
backend = service.least_busy(operational=True, simulator=False)
print(f"-> Computador quântico real selecionado: {backend.name}")


# 3. Criação do Circuito (Exemplo: Codificação Superdensa para os bits '10')
def criar_circuito_superdensa():
  b0, b1 = 1, 0  # Bits de exemplo que queremos transmitir
  qc = QuantumCircuit(2, 2)

  # Passo 1: Criação do estado emaranhado (Bell state)
  qc.h(0)
  qc.cx(0, 1)
  qc.barrier()

  # Passo 2: Alice aplica operações baseadas nos bits clássicos
  if b1 == 1:
    qc.z(0)
  if b0 == 1:
    qc.x(0)
  qc.barrier()

  # Passo 3: Bob decodifica o estado
  qc.cx(0, 1)
  qc.h(0)

  # Medição final
  qc.measure([0, 1], [0, 1])
  return qc


circuito_dense = criar_circuito_superdensa()

# 4. Transpila o circuito para o hardware específico da QPU escolhida
print("Transpilando o circuito para o hardware da QPU...")
circuito_compilado = transpile(circuito_dense, backend)

# 5. Envia o job para a fila da IBM Quantum (utilizando o SamplerV2 padrão do Qiskit 1.0+)
print("Enviando job para a QPU real da IBM... (Isso pode entrar em fila)")
sampler = Sampler(mode=backend)
job = sampler.run([circuito_compilado], shots=1024)

print(f"-> Job ID gerado: {job.job_id()}")
print("Aguardando o processamento na nuvem da IBM...")

# 6. Recupera e exibe os resultados da QPU real
result = job.result()
pub_result = result[0]
counts = pub_result.data.c.get_counts()

print("\n=== RESULTADOS OBTIDOS NA QPU REAL DA IBM ===")
print(counts)