import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile
from qiskit.visualization import plot_histogram
from qiskit_aer import Aer
from qiskit_aer.noise import NoiseModel, pauli_error

#Inicializa o simulador e a quantidade de shots

simulador = Aer.get_backend("qasm_simulator")
total_shots = 1024

print("===================================================================")
print("INICIANDO SIMULAÇÕES DO PROJETO")
print("===================================================================\n")


# definindo os circuitos


def criar_circuito_dense_coding():
    """Cria o circuito de Codificação Superdensa com 2 qubits"""
    b0, b1 = 1, 0               # Bits de Alice
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.barrier()

    if b1 == 1:
        qc.z(0)
    if b0 == 1:
        qc.x(0)
    qc.barrier()
    qc.cx(0, 1)
    qc.h(0)
    qc.measure([0, 1], [0, 1])
    return qc



def criar_circuito_ghz(n_qubits):
    """Cria o circuito de Estado GHZ para n qubits"""
    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(0)

    for i in range(n_qubits - 1):
        qc.cx(i, i + 1)
    qc.barrier()
    qc.measure(range(n_qubits), range(n_qubits))
    return qc


circuito_dense = criar_circuito_dense_coding()


# 2 . TESTE DE PROBABILIDADE DE ERRO


lista_probabilidades = [0.01, 0.1, 0.3, 0.5]

print("=== 1. TESTES DE VARIAÇÃO DE PROBABILIDADE (SUPERDENSA) ===")
for p in lista_probabilidades:
    erro_x = pauli_error([("X", p), ("I", 1 - p)])
    erro_y = pauli_error([("Y", p), ("I", 1 - p)])
    erro_z = pauli_error([("Z", p), ("I", 1 - p)])

    modelo_ruido = NoiseModel()
    modelo_ruido.add_all_qubit_quantum_error(erro_x, ["x"])
    modelo_ruido.add_all_qubit_quantum_error(erro_y, ["y"])
    modelo_ruido.add_all_qubit_quantum_error(erro_z, ["z"])

    circuito_compilado_ruido = transpile(circuito_dense, simulador)
    resultado_ruido = simulador.run(
        circuito_compilado_ruido, shots=total_shots, noise_model=modelo_ruido
    ).result()
    contagens_ruido = resultado_ruido.get_counts()

    print(f" -> Contagens com ruído (p = {p}): {contagens_ruido}")




#3. EXECUÇÃO COMPARATIVA (teste ideal vs. teste com ruido padrão)


print(
    "\n=== 2. EXECUÇÃO COMPARATIVA (Ideal vs Ruído Padrão   p=0.05) ==="
)

p_padrao = 0.05
erro_x_base = pauli_error([("X", p_padrao), ("I", 1 - p_padrao)])
erro_y_base = pauli_error([("Y", p_padrao), ("I", 1 - p_padrao)])
erro_z_base = pauli_error([("Z", p_padrao), ("I", 1 - p_padrao)])

modelo_ruido_base = NoiseModel()
modelo_ruido_base.add_all_qubit_quantum_error(erro_x_base, ["x"])
modelo_ruido_base.add_all_qubit_quantum_error(erro_y_base, ["y"])
modelo_ruido_base.add_all_qubit_quantum_error(erro_z_base, ["z"])

# Circuito Limpo (Sem Ruído)
circuito_compilado_limpo = transpile(circuito_dense, simulador)
resultado_limpo = simulador.run(
    circuito_compilado_limpo, shots=total_shots
).result()
contagens_limpas = resultado_limpo.get_counts()

# Circuito com Ruído Padrão
circuito_compilado_ruido_base = transpile(circuito_dense, simulador)
resultado_ruido_base = simulador.run(
    circuito_compilado_ruido_base,
    shots=total_shots,
    noise_model=modelo_ruido_base,
).result()
contagens_ruido_base = resultado_ruido_base.get_counts()

print(" -> Contagens Sem Ruído (Ideal): ", contagens_limpas)
print(" -> Contagens Com Ruído (p=0.05):  ", contagens_ruido_base)

# Gráfico Comparativo 1 (Abre a janela com o gráfico na tela)
print(" [Gerando gráfico comparativo da Superdensa... Feche a janela para continuar]")
plot_histogram(
    [contagens_limpas, contagens_ruido_base],
    legend=["Ideal (Sem Ruído)", "Com Ruído de Pauli (p=0.05)"],
)
plt.title("Comparação: Codificação Superdensa Com e Sem Ruído")
plt.show()



#4.  EXECUÇÃO PARA ESTADOS GHZ EM DIFERENTES ESCALAS (N=5 e N=25)




print("\n=== 3. SIMULAÇÃO DE ESTADOS GHZ (Escalabilidade N=5 e N=25) ===")
tamanhos_ghz = [5, 25]

for n in tamanhos_ghz:
  print(f"\nSimulando Estados GHZ com N = {n} qubits...")
  circuito_ghz = criar_circuito_ghz(n)

  circuito_compilado_ghz = transpile(circuito_ghz, simulador)
  resultado_ghz_ruido = simulador.run(
      circuito_compilado_ghz, shots=total_shots, noise_model=modelo_ruido_base
  ).result()
  contagens_ghz_ruido = resultado_ghz_ruido.get_counts()

  print(f" -> Total de estados distintos encontrados: {len(contagens_ghz_ruido)}")
  print(f" -> Amostra de resultados GHZ ({n} qubits com ruído): ")
  for estado, contagem in list(contagens_ghz_ruido.items())[:4]:
    print(f"    Estado '{estado}': {contagem} vezes")

  # Se for N=5, gera um histograma visual excelente para printar no relatório
  if n == 5:
    print(
        " [Gerando gráfico do Estado GHZ (N=5)... Feche a janela para"
        " finalizar]"
    )
    plot_histogram(
        contagens_ghz_ruido, title="Estado GHZ (N = 5 qubits) com Ruído"
    )
    plt.show()

print(
    "\n====================================================================="
)
print(" TODAS AS SIMULAÇÕES FORAM CONCLUÍDAS COM SUCESSO!")
print(
    "====================================================================="
)