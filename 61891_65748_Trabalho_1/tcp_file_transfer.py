from socket import *
import os
import socket
import time

BUFFER_SIZE = 1024
SERVER_DIR = "serverDir"

#sends file to client
def handle_getFile(server_addr, client_tcp_port):
    #print("server_addr:", server_addr)
    #print("client_tcp_port:", client_tcp_port)
    #print("TCP GET command")
    TCPSocket = socket.socket(family=AF_INET, type=SOCK_STREAM)
    print("TCP socket init success")
    #print("socket.gethostbyname(socket.gethostbyname):", socket.gethostbyname(socket.gethostname()))

    #TCPSocket.bind((socket.gethostbyname(socket.gethostname()), 0))
    #print("TCP socket bind success")
    
    #print("server_addr:", server_addr)
    #print("client_tcp_port:", client_tcp_port)

    #time.sleep(1)
    TCPSocket.connect((server_addr, int(client_tcp_port)))
    print("TCP socket connect success")

    
    print("Waiting for client to request file")
    fileName = TCPSocket.recv(BUFFER_SIZE).decode()
    print("File requested: ", fileName)
    filePath = os.path.join(SERVER_DIR, fileName)
    #print("File path: ", filePath)
    file = open(filePath, "rb")
    data = file.read(BUFFER_SIZE)
    #while data:
    
    print("Sending file: ", fileName)
    print("Getting file data")
    while (data):
        TCPSocket.send(data)
        #time.sleep(1)
        #print(".",end='')
        data = file.read(BUFFER_SIZE)

    file.close()
    TCPSocket.close()
    print("File sent")


    

#get's file from client
def handle_putFile(server_addr, client_tcp_port):
    #print("server_addr:", server_addr)
    #print("client_tcp_port:", client_tcp_port)
    #print("TCP PUT command")
    TCPSocket = socket.socket(family=AF_INET, type=SOCK_STREAM)
    print("TCP socket init success")
    #print("socket.gethostbyname(socket.gethostbyname):", socket.gethostbyname(socket.gethostname()))

    #TCPSocket.bind((socket.gethostbyname(socket.gethostname()), 0))
    #print("TCP socket bind success")
    
    #print("server_addr:", server_addr)
    #print("client_tcp_port:", client_tcp_port)

    TCPSocket.connect((server_addr, int(client_tcp_port)))
    print("TCP socket connect success")

    print("Waiting for client to send file")
    fileName = TCPSocket.recv(BUFFER_SIZE).decode()
    print("Receiving file: ", fileName)
    filePath = os.path.join(SERVER_DIR, fileName)
    #print("File path: ", filePath)
    file = open(filePath, "wb")

    data = TCPSocket.recv(BUFFER_SIZE)
    ##file.write(data)
    print("Getting file data")

    while (data):
        file.write(data)
        #time.sleep(1)
        #print(".",end='')
        data = TCPSocket.recv(BUFFER_SIZE)

    file.close()
    TCPSocket.close()
    print("File received")


    
