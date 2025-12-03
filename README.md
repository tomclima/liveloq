# liveloq
Simulation of distributed quantum systems with from QuNetSim

# Install dependencies
The project only has one dependency: [QuNetSim](https://tqsd.github.io/QuNetSim/index.html), which you can install via pip with
```py
python -m venv .venv
source .venv/bin/activate
pip install qunetsim
```


# Exmaple of a simple nework
```py
from qunetsim.components import Host, Network
from qunetsim.objects import Message, Qubit, Logger
from qunetsim.backends import EQSNBackend
Logger.DISABLED = True

# create the EQSN backend object
backend = EQSNBackend()


def protocol_1(host, receiver):
    # Here we write the protocol code for a host.
    for i in range(5):
        s = 'Hi {}.'.format(receiver)
        print("{} sends: {}".format(host.host_id, s))
        host.send_classical(receiver, s, await_ack=True)
    for i in range(5):
        q = Qubit(host)
        q.X()
        print("{} sends qubit in the |1> state".format(host.host_id))
        host.send_qubit(receiver, q, await_ack=True)
        host.send_epr(receiver, await_ack=True)


def protocol_2(host, sender):
    # Here we write the protocol code for another host.
    for i in range(5):
        sender_message = host.get_classical(sender, wait=5, seq_num=i)
        print("{} Received classical: {}".format(host.host_id, sender_message.content))
    for i in range(5):
        q = host.get_data_qubit(sender, wait=10)
        l = host.get_epr(sender, wait=10)
        m = q.measure()
        m2 = l.measure()
        print("{} measured: {}".format(host.host_id, m))
        print(m2)


def main():
    network = Network.get_instance()
    nodes = ['alice', 'bob']
    network.generate_topology(nodes, 'star')
    network.start(nodes)

    host_alice = network.get_host('alice')
    host_bob = network.get_host('bob')

    t1 = host_alice.run_protocol(protocol_1, (host_bob.host_id,))
    t2 = host_bob.run_protocol(protocol_2, (host_alice.host_id,), blocking=True)
    network.stop(True)


if __name__ == '__main__':
    main()

```

## Network boilerplate
```py
from qunetsim.components import Host, Network
from qunetsim.objects import Qubit
import numpy as np
import random

backend = EQSNBackend()

network = Network.get_instance()
network.start()

alice = Host('Alice')
bob = Host('Bob')

alice.add_connection(bob.host_id)
bob.add_connection(alice.host_id)

alice.start()
bob.start()

network.add_hosts([alice, bob])

```
