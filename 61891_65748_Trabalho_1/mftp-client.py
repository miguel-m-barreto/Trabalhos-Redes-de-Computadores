from cmd_line import parse_client_args
from socket import *
import socket
import os
import time

server_addr = parse_client_args()[0]
UDP_SPort = parse_client_args()[1]
TCP_CPort = parse_client_args()[2]

BUFFER_SIZE = 1024

CLIENT_DIR = "clientDir"

def send_udp_command(command, udp_socket):
    udp_socket.sendto(command.encode(), (server_addr, UDP_SPort))
    response = udp_socket.recvfrom(BUFFER_SIZE)
    return response[0].decode()

def handle_get(filename, local_filename, udp_socket, tcp_socket):
    command = "GET {} {} {} {} {}".format(filename, local_filename, CLIENT_DIR, socket.gethostbyname(socket.gethostname()), TCP_CPort)

    #print("Sending command: ", command)
    response = send_udp_command(command, udp_socket)
    #print("Got Response: ", response)

    if response.startswith('nack'):
        print("Error:", response)
        return response

    print("Waiting for server to connect and send file...")
    scs, addr = tcp_socket.accept()
    print("Accepted connection from server with the address {}".format(addr))

    # Wait for server to send file
    #print("Accepted connection from server")
    #print(scs)

    print("Sending fileName")
    scs.send(filename.encode())
    data = scs.recv(BUFFER_SIZE)

    print("Data received")
    dir = os.path.join(CLIENT_DIR, local_filename)
    file = open(dir, "wb")

    print("Receiving file")
    print("Getting file data")
    while (data):
        file.write(data)
        #time.sleep(1)
        #print(".",end='')
        data = scs.recv(BUFFER_SIZE)

    ###data = scs.recv(BUFFER_SIZE)
    #print("Data received: ", data)    

    file.close()
    scs.close()
    print("File received")



def handle_put(local_filename, filename ,udp_socket, tcp_socket):
    command = "PUT {} {} {} {} {}".format(local_filename, filename,CLIENT_DIR, socket.gethostbyname(socket.gethostname()), TCP_CPort)
    #print("Sending command: ", command)

    response = send_udp_command(command, udp_socket)
    #print("Got Response: ", response)

    if response.startswith('nack'):
        print("Error:", response)
        return response
    
    print("Waiting for server to connect and receive file...")
    scs, addr = tcp_socket.accept()
    print("Accepted connection from server with the address {}".format(addr))

    # Wait for server to receive file
    #print("Accepted connection from server")
    #print(scs)

    print("Sending fileName")
    scs.send(filename.encode())

    filePath = os.path.join(CLIENT_DIR, local_filename)
    file = open(filePath, "rb")
    print("Getting data")
    data = file.read(BUFFER_SIZE)

    print("Sending file")
    ##scs.send(data)
    print("Getting file data")
    while (data):
        scs.send(data)
        #time.sleep(1)
        #print(".",end='')
        data = file.read(BUFFER_SIZE)


    file.close()
    scs.close()
    print("File sent")



def handle_exec(command_file, udp_socket, tcp_socket):
    try:
        file_path = os.path.join(".", command_file)
        file = open(file_path, 'r')
        
        lines = file.readlines()
        
        #for to Process each line in the file
        for line in lines:
            command = line.strip().lower()
            # Skip empty lines (pensei necessário que achas?)
            if command == "":
                continue  

            #if command == 'quit':
             #   print("Closing client.")
              #  send_udp_command('QUIT', udp_socket)
               # udp_socket.close()
                #break
            
            print("Executing command: {}".format(command))

            # Handle commands
            command_selector(command, udp_socket, tcp_socket)
            
    
    except FileNotFoundError:
        print("Error: The file '{}' does not exist.".format(command_file))
    except Exception as e:
        print("Error while processing exec file: {}".format(e))



def command_selector(user_input, udp_socket, tcp_socket):
    if user_input == 'dir':
            print(send_udp_command('DIR', udp_socket))
    elif user_input.startswith('get') and len(user_input.split()) == 3:
            remote_filename, local_filename = user_input.split()[1], user_input.split()[2]
            handle_get(remote_filename, local_filename, udp_socket, tcp_socket)
    elif user_input.startswith('put') and len(user_input.split()) == 3:
            local_filename, remote_filename = user_input.split()[1], user_input.split()[2]
            handle_put(local_filename, remote_filename, udp_socket, tcp_socket)
    elif user_input.startswith('exec') and len(user_input.split()) == 2:
            command_file = user_input.split()[1]
            handle_exec(command_file, udp_socket, tcp_socket)
    else:
            print("Unknown command. Please use dir, get, put, exec, or quit.")
        

def main():
    # UDP socket for sending commands
    udp_socket = socket.socket(family=socket.AF_INET, type=socket.SOCK_DGRAM)
    tcp_socket = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM)

    tcp_socket.bind((socket.gethostbyname(socket.gethostname()), TCP_CPort))
    print("TCP socket bind success")

    print("Client started at {} on UDP port {} and TCP port {}".format(socket.gethostbyname(socket.gethostname()), UDP_SPort, TCP_CPort))

    tcp_socket.listen(1)
    print("TCP socket listen success")
    

    while True:
        user_input = input("Enter command (dir/get/put/exec/quit): ").strip().lower()
        
        if user_input == 'quit':
            print("Closing client.")
            send_udp_command('QUIT', udp_socket)
            udp_socket.close()
            break
        else:
            command_selector(user_input, udp_socket, tcp_socket)

    udp_socket.close()
    tcp_socket.close()

if __name__ == "__main__":
    main()