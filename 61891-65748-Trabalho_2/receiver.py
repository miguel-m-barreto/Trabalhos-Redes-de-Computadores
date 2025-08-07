import sys
from socket import *
import threading
import time
import queue
import pickle
import random

def sendAck( ackNo, sock, end ):
    rand = random.randint(0,9)
    if rand > 1:
        toSend = (ackNo,)
        msg = pickle.dumps( toSend)
        sock.sendto( msg, end)
        print("Sent ack for block {}".format(ackNo))

# Receive the block from the sender, deserialize and send the ACK
#bSize is the size of the block to be received from the sender

def rx_thread( s, sender, que, bSize):
    seqNo = 1
    while True:
        b, rem = s.recvfrom( bSize + 256 )
        bl = pickle.loads( b )
        print("Received block with seqNo {} \ndata: {}".format(bl[0], bl[1]))
        if bl[0] == seqNo:
            print("Sending ack for seqNo {}".format(seqNo))
            que.put( bl[1] )
            sendAck( seqNo, s, sender )
            print("seqNo to increment: {}".format(seqNo))
            seqNo = seqNo + 1
            print("seqNo incremented: {}".format(seqNo))
        else:
            print("Sending ack for seqNo {}".format(seqNo))
            sendAck( seqNo, s, sender )

        print("block: {}, bsize".format(bl[1] , len(bl[1])))
        if len(bl[1]) < bSize:
            print("Last block received")
            sendAck( -1, s, sender )
            #que.put(None)
            break
    return
    
def receiveNextBlock( q ):
    return q.get()

def main(sIP, sPort, fNameRemote, fNameLocal, chunkSize):

    s = socket( AF_INET, SOCK_DGRAM)
    #interact with sender without losses
    request = (fNameRemote, chunkSize)
    req = pickle.dumps(request)
    sender = (sIP, sPort)
    print("sending request")
    s.sendto( req, sender)
    print("waiting for reply")
    rep, ad = s.recvfrom(128)
    reply = pickle.loads(rep)
    print(f"Received reply: code = {reply[0]} fileSize = {reply[1]}")
    if reply[0]!=0:
        print(f'file {fNameRemote} does not exist in sender')
        sys.exit(1)
    #start transfer with data and ack losses
    fileSize = reply[1]
    q = queue.Queue( )
    tid = threading.Thread( target=rx_thread, args=(s, sender, q, chunkSize))
    tid.start()
    # falta testar se existe o ficheiro local
    f = open( fNameLocal, 'wb')
    noBytesRcv = 0
    while noBytesRcv < fileSize:
        
        print('Going to receive; noByteRcv={}'.format(noBytesRcv))
        b = receiveNextBlock( q )
        #if b is None:
         #   print("Last block received")
        # print("End of file transfer")
          #  break
        print('Block received; block: {} size={}'.format(b, len(b)))
        sizeOfBlockReceived = len(b)
        print("Size of block received: {}".format(sizeOfBlockReceived))
        if sizeOfBlockReceived > 0:
            f.write(b)
            print('Block written to file {} block data {}'.format(sizeOfBlockReceived, b))
            noBytesRcv += sizeOfBlockReceived    
        #else:
         #   break  


    f.close()
    tid.join()
       

if __name__ == "__main__":
    # python receiver.py senderIP senderPort fileNameInSender fileNameInReceiver chunkSize
    if len(sys.argv) != 6:
        print("Usage: python receiver.py senderIP senderPort fileNameRemote fileNameLocal chunkSize")
        sys.exit(1)

    print("Receiver started")
    senderIP = sys.argv[1]
    senderPort = int(sys.argv[2])
    fileNameRemote = sys.argv[3]
    fileNameLocal = sys.argv[4]
    chunkSize = int(sys.argv[5])
    print("Ready")
    main( senderIP, senderPort, fileNameRemote, fileNameLocal, chunkSize)
    
