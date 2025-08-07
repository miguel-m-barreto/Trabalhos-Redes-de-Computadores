#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys  # needed to access the command-line arguments

def parse_server_args():
    if len(sys.argv) != 3:
        print("Usage: python mftp-server.py <server_addr> <UDP_SPort>")
        sys.exit(1)

    server_addr = sys.argv[1]
    udp_port = int(sys.argv[2])
    return server_addr, udp_port


def parse_client_args():
    if len(sys.argv) != 4:
        print("Usage: python mftp-client.py <server_addr> <UDP_SPort> <TCP_CPort>")
        sys.exit(1)

    server_addr = sys.argv[1]
    udp_port = int(sys.argv[2])
    tcp_port = int(sys.argv[3])
    return server_addr, udp_port, tcp_port


def main():
    print("Testing ... ")
    n = len(sys.argv)       #get number of arguments
    
    print("Number of arguments: ",n-1)
    print("Argument list: ")
    
    for i in range(1,n):    #list all arguments
        print(str(sys.argv[i]))
    
if __name__ == "__main__":  #check if the module is being run as the main program
    main()
