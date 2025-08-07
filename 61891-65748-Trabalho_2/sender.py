import sys
import os
from socket import *
import threading
import time
import queue
import pickle
import random
import select

#number of blocks to be acknowledged
blocksInWindow = 0
#an array that stores the blocks
window = []

#sends a datagram to the receiver
#(blockNo, contents) is the datagram
#sock is the socket
def sendDatagram( blockNo, contents, sock, end ):
    rand = random.randint(0,9)
    if rand > 1:
        toSend = (blockNo, contents)
        msg = pickle.dumps(toSend)
        sock.sendto(msg, end)
        
def waitForAck( s, seg ):
    print("Waiting for acknowledgment")
    rx, tx, er = select.select([s], [], [], seg)
    print("Received acknowledgment inside WaitForAck")
    return rx != []


# TODO
# Proccess the acks
# Resend the blocks that were not acked
# Notify the main thread that a block was acked
#(s, rem, windowSize, windowCond, timeOutInSec)
# windowSize is the number of blocks that can be sent to the receiver without waiting for an acknowledgment
def tx_thread(s, receiver, windowSize, cond, timeout):
    global blocksInWindow, window
    acked = 1  # first acknowledged block
    
    
    while True:
        cond.acquire()

        # checks if there are blocks to be sent
        while blocksInWindow == 0 and acked >= len(window):
            print("Waiting for blocks to be sent")
            cond.wait()
            print("Stoping wait. Blocks are ready to be sent")
            

        #waits for an acknowledgment from the receiver with a maximum waiting time of timeout secs
        print("Waiting for acknowledgment")
        if waitForAck(s, timeout):
            print("Received acknowledgment")
            # gets the serialized ack message from the receiver
            ackMsg, _ = s.recvfrom(256)
            # deserializes the ack message, thus storing on "ackNum" the seq number of the block that was just acknowledged
            ackNum = pickle.loads(ackMsg)[0]

            print("Received acknowledgment for block {}".format(ackNum))

            # the equal sign is there cause the receiver may send the same acknowledgments in case they were lost
            if ackNum <= acked:
                seqNo = ackNum
                for (seqNo, data) in window:
                    if seqNo <= ackNum:  # Resend only the requested blocks
                        sendDatagram(seqNo, data, s, receiver)
                
                acked = seqNo
                #cond.notify_all()
                
            elif ackNum > acked:
                while acked < ackNum and blocksInWindow > 0:
                    window.pop(0)  # Remove acknowledged block
                    blocksInWindow -= 1
                    acked += 1  # Slide the window

                cond.notify_all()
            else:
                seqNo = ackNum
                for (seqNo, data) in window:
                        sendDatagram(seqNo, data, s, receiver)
                        window.pop(0)  # Remove acknowledged block
                        blocksInWindow -= 1
                        acked += 1  # Slide the window
                
        else:
            # timeout
            # not all blocks were acked by the receiver, so it tries to send them again
            print("Timeout. Resending blocks")
            seqNo = acked
            for (seqNo, data) in window:
                if (seqNo) < ackNum:  # resend blocks starting from the last acknowledged block
                    sendDatagram(seqNo, data, s, receiver)
                    
        
            #cond.notify_all() 

        cond.notify_all()
    
        # checks if all the sent-to-receiver blocks were acknowledged
        if (blocksInWindow == 0 and len(window) == 0):
            # if all blocks were acknowledged, the thread ends
            # if the lock is locked, it releases it
            #if cond.locked():
                #cond.release()
            break
        
        if ackNum == -1:
            break

        cond.release()


    

    cond.release()      
    return
            

def sendBlock( seqNo, fileBytes, s, receiver, windowSize, cond ): # producer
    global blocksInWindow, window
    # acquire the lock
    cond.acquire()

    while blocksInWindow >= windowSize:
        cond.wait()

    # sending the block to the receiver/client

    print("Sending block with seqNo on sendingBlocks{}".format(seqNo))
    sendDatagram(seqNo, fileBytes, s, receiver)

    # add the block to the window
    print("Adding block {} to the window".format(seqNo))
    window.append((seqNo, fileBytes))
    blocksInWindow += 1

    # Notify the main thread that a block was sent
    cond.notify()
    
    # Release the lock
    cond.release()
    return

def main(hostname, senderPort, windowSize, timeOutInSec):
    s = socket( AF_INET, SOCK_DGRAM )
    s.bind((hostname, senderPort))
    # interaction with receiver; no datagram loss
    buf, rem = s.recvfrom( 256 )
    req = pickle.loads( buf)
    fileName = req[0]
    blockSize = req[1]
    result = os.path.exists(fileName)
    if not result:
        print(f'file {fileName} does not exist in server')
        reply = ( 1, 0 )
        rep=pickle.dumps(reply)
        s.sendto( rep, rem )
        sys.exit(1)
    fileSize = os.path.getsize(fileName)
    reply = ( 0, fileSize)
    rep = pickle.dumps(reply)
    s.sendto( rep, rem )
    # file transfer; datagram loss possible
    windowCond = threading.Condition()
    tid = threading.Thread(target = tx_thread,
                            args = (s, rem, windowSize, windowCond, timeOutInSec))
    tid.start()
    f = open( fileName, 'rb')
    blockNo = 1
    
    while True:
        b = f.read( blockSize )
        sizeOfBlockRead = len(b)
        if sizeOfBlockRead > 0:
            sendBlock( blockNo, b, s, rem, windowSize, windowCond)
        if sizeOfBlockRead == blockSize:
            blockNo=blockNo+1
        else:
            break
    f.close()
    tid.join()


if __name__ == "__main__":
    # python sender.py senderPort windowSize timeOutInSec

    if len(sys.argv) != 4:
        print("Usage: python sender.py senderPort windowSize timeOutInSec")
    else:
        print("Sender started")
        senderPort = int(sys.argv[1])
        windowSize = int(sys.argv[2])
        timeOutInSec = int(sys.argv[3])
        hostname = gethostbyname(gethostname())
        print("Ready to send")
        main( hostname, senderPort, windowSize, timeOutInSec)
