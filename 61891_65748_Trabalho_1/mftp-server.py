from udp_command_handler import handle_command
from cmd_line import parse_server_args
from socket import *

import socket

serverIP = parse_server_args()[0]
UDP_SPort = parse_server_args()[1]

bufferSize = 1024

# UDP SOCKET - FOR COMMANDS
UDPServerSocket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)
UDPServerSocket.bind((serverIP, UDP_SPort))


print("Server started at {} on UDP port {}".format(serverIP, UDP_SPort))

while True:
    try:
        bytesAddressPair = UDPServerSocket.recvfrom(bufferSize)
        message = bytesAddressPair[0].decode()
        clientAddress = bytesAddressPair[1]
        command = message
        print("Received command: ", command)
        print("Client address: ", clientAddress)

        # udp_command_handler.py
        handle_command(command, clientAddress, UDPServerSocket)

    except Exception as e:
        print("Error processing command {}".format(e))  
