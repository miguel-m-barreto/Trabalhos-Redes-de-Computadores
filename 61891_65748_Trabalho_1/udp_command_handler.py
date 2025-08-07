from socket import *
from getDirFiles import list_dir_files, list_dir_directories
from tcp_file_transfer import handle_getFile, handle_putFile
import time

ack = 'ack' #command executed successfully
nack0 = 'nack 0' #unknown command
nack1 = 'nack 1' #invalid number of arguments
nack2 = 'nack 2' #file already exists
nack3 = 'nack 3' #file does not exist

SERVER_DIR = "serverDir"
BUFFER_SIZE = 1024

def handle_command(command, clientAddress, udpSocket):
    commandParts = command.split()
    print("Received command on handle: {}".format(command))
    #print("Command parts: ", commandParts)
    handler = commandParts[0].upper()

    if handler == 'DIR':
        print("Client {} requested directory listing".format(clientAddress))
        handle_dir_command(clientAddress, udpSocket)

    elif handler == 'QUIT':
        print("Client {} closed connection.".format(clientAddress))
        udpSocket.sendto(ack.encode(), clientAddress)

    elif handler == 'GET':
        print("Client {} requested file transfer 'Get'".format(clientAddress))
        if len(commandParts) < 5:
            print("Invalid number of arguments")
            udpSocket.sendto(nack1.encode(), clientAddress)
        else:
            handle_get(commandParts[1], commandParts[2], commandParts[3], commandParts[4],  commandParts[5], clientAddress, udpSocket)

    elif handler == 'PUT':
        print("Client {} requested file transfer 'Put'".format(clientAddress))
        if len(commandParts) < 5:
            udpSocket.sendto(nack1.encode(), clientAddress)
        else:
            handle_put(commandParts[1], commandParts[2] ,commandParts[3], commandParts[4], commandParts[5], clientAddress, udpSocket)

    else:
        print("Unknown command from {}".format(clientAddress))
        handle_unknown_command(clientAddress, udpSocket)


def handle_dir_command(clientAddress, udpSocket):
    try:
        files = list_dir_files(SERVER_DIR)
        sub_directories = list_dir_directories(SERVER_DIR)

        response = format(len(files)) + ":" + ":".join(files)
        if len(sub_directories) > 0:
            response = response + ":" + ":".join(sub_directories)
        udpSocket.sendto(response.encode(), clientAddress)

        print("Sent directory listing to {}".format(clientAddress))

    except Exception as e:
        udpSocket.sendto(nack1.encode(), clientAddress)
        print("Error processing DIR command: {}".format(e))


def handle_unknown_command(clientAddress, udpSocket):
    udpSocket.sendto(nack0.encode(), clientAddress)
    print("Unknown command from {}".format(clientAddress))


def handle_get(remoteFileName, fileName, clientDir, serverAddr, tcpPort, clientAddress, udpSocket):
    filesOnClient = list_to_upperCase(list_dir_files(clientDir))
    print("filesOnClient: ", filesOnClient)

    filesOnServer = list_to_upperCase(list_dir_files(SERVER_DIR))
    print("filesOnServer: ", filesOnServer)

    if fileName.upper() in filesOnClient:
        udpSocket.sendto(nack2.encode(), clientAddress)
        print("a file with the indicated name already exists on the client")
    elif remoteFileName.upper() not in filesOnServer:
        udpSocket.sendto(nack3.encode(), clientAddress)
        print("the indicated file does not exist on the server")
    else:
        #Acknowledge the command and wait for file transfer
        udpSocket.sendto(ack.encode(), clientAddress)
        #time.sleep(2)

        print("Transfering file...")
        handle_getFile(serverAddr, tcpPort)
    
    

def handle_put(localFileName, remoteFileName, clientDir, serverAddr, tcpPort, clientAddress, udpSocket):
    filesOnClient = list_to_upperCase(list_dir_files(clientDir))
    print("filesOnClient: ", filesOnClient)

    filesOnServer = list_to_upperCase(list_dir_files(SERVER_DIR))
    print("filesOnServer: ", filesOnServer)

    if localFileName.upper() not in filesOnClient:
        udpSocket.sendto(nack3.encode(), clientAddress)
        print("the indicated file does not exist on the client")
    elif remoteFileName.upper() in filesOnServer:
        udpSocket.sendto(nack2.encode(), clientAddress)
        print("a file with the indicated name already exists on the server")
    else:
        #Acknowledge the command and wait for file transfer
        udpSocket.sendto(ack.encode(), clientAddress)
        #time.sleep(2)

        print("Transfering file...")
        handle_putFile(serverAddr, tcpPort)

#from w3Schools
def list_to_upperCase(list):
    return [x.upper() for x in list]