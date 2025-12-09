from qunetsim.components import Host, Network
from qunetsim.objects import Qubit, Message
from qunetsim.backends import EQSNBackend
import numpy as np
import random

backend = EQSNBackend()

def create_random_qbit(host):
    print(f"{host.host_id}: generating random state")
    q = Qubit(host)
    q.rx(random.uniform(0, 2*np.pi))
    q.ry(random.uniform(0, 2*np.pi))
    q.rz(random.uniform(0, 2*np.pi))
    print(backend.statevector(q)[1])
    print("")
    return q


def alice_protocol(host : Host, bob_id, alices_state : Qubit):
    
    print(f"Alice: sending entangled qbit to bob")
    host.send_epr(bob_id, await_ack=True)
    qent : Qubit | None = host.get_epr(bob_id, wait=5)

    assert(isinstance(qent, Qubit)), "Error: Did not receive entangled qubit"


    alices_state.cnot(qent)


    qent_measure = qent.measure()

    print("Alice: sending classical bits to bob")
    alice.send_classical(bob_id, message=f"X:{qent_measure}", await_ack=True)

    bit : Message | None = host.get_next_classical(bob_id)
    assert (isinstance(bit, Message)), f"TypeError: Expected str, received {type(bit)}"
    if(bit.content[-1] == '1'):
        alices_state.Z()
    
    print("Alice: final state after applying correction")
    print(backend.statevector(alices_state)[1])
    return

def bob_protocol(host : Host, alice_id, bob_state : Qubit):
    
    qent : Qubit | None = host.get_epr(alice_id, wait=10)
    assert(isinstance(qent, Qubit)), "Error: Did not receive entangled qubit"

    print("Bob: entangled bit received")
    print(backend.statevector(qent)[1])
    print("")

    bit = host.get_next_classical(alice_id)
    assert (isinstance(bit, Message)), f"TypeError: Expected str, received {type(bit)}"
    if(bit.content[-1] == '1'):
        qent.X()
    
    qent.cnot(bob_state)

    qent.H()

    qent_measure = qent.measure()

    bob.send_classical(alice_id, message=f"Z:{qent_measure}", await_ack=True)
    
    print("bobs_state after cnot")
    print(backend.statevector(bob_state)[1])
    print("\n")


    return


def get_teleport_bits(host : Host, alice_id):
    bit1 : Message | None = host.get_next_classical(alice_id)
    assert (isinstance(bit1, Message)), f"TypeError: Expected str, received {type(bit1)}" 
    assert (bit1.content[0] == 'Z'), f"TypeError: Expected Z:val, received {bit1}"


    bit2 : Message | None  = host.get_next_classical(alice_id)
    assert (isinstance(bit2, Message)), f"TypeError: Expected str, received {type(bit2)}" 
    assert (bit2.content[0] == 'X'), f"ValueError: Expected X:val, received {bit2}"
    
    print(f"Bob: classical bits received: {bit1.content}, {bit2.content}")

    return (int(bit1.content[-1]), int(bit2.content[-1]))





network : Network | None = Network.get_instance()
assert(isinstance(network, Network)), "Error: Could not get network instance"
network.start()

alice = Host('Alice')
bob = Host('Bob')

alice.add_connection(bob.host_id)
bob.add_connection(alice.host_id)


bob.start()
alice.start()

network.add_hosts([alice, bob])

## initialization of random state
random_state : Qubit = create_random_qbit(alice)
random_state_2 : Qubit = create_random_qbit(bob)

alice.run_protocol(alice_protocol, (bob.host_id, random_state))
bob.run_protocol(bob_protocol, (alice.host_id, random_state_2), blocking=True)


network.stop(True)