#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Oct  4 13:42:42 2022

@author: carmen
To get and print a directory content
"""
import os

def list_dir_files():
    # get the list of all files and directories
    dir_path = "."      # current path 
    dir_list = os.listdir(dir_path)
    
    #print("Files and directories in '", dir_path, "' :")
    
    # print all files and subdirs
    #print("ALL")
    #for x in dir_list:
        #print(x)

    # list to store files
    res = []

    # print files only
    for path in dir_list:
        # check if current path is a file
        if os.path.isfile(os.path.join(dir_path, path)):
            res.append(path)

    #print("FILES")
    #for f in res: 
        #print(f)

    return res

#list all files from given directory
def list_dir_files(dir):
    # get the list of all files and directories
    dir_path = dir      # path 
    dir_list = os.listdir(dir_path)
    
    #print("Files and directories in '", dir_path, "' :")
    
    # print all files and subdirs
    #print("ALL")
    #for x in dir_list:
        #print(x)

    # list to store files
    res = []

    # print files only
    for path in dir_list:
        # check if current path is a file
        if os.path.isfile(os.path.join(dir_path, path)):
            res.append(path)

    #print("FILES")
    #for f in res: 
        #print(f)

    return res
    

def list_dir_directories():
    # get the list of all files and directories
    dir_path = "."      # current path 
    dir_list = os.listdir(dir_path)
    
    #print("directories in '", dir_path, "' :")
    
    # print all files and subdirs
    #print("ALL")
    #for x in dir_list:
        #print(x)

    #list to store directories
    directories = []

    # print files only
    for path in dir_list:
        if os.path.isdir(os.path.join(dir_path, path)):
            directories.append(path)

    #print("DIRECTORIES")
    #for d in directories:
        #print(d)

    return directories

def list_dir_directories(dir_path):
    # get the list of all files and directories
    dir_list = os.listdir(dir_path)
    
    #print("directories in '", dir_path, "' :")
    
    # print all files and subdirs
    #print("ALL")
    #for x in dir_list:
        #print(x)

    #list to store directories
    directories = []

    # print files only
    for path in dir_list:
        if os.path.isdir(os.path.join(dir_path, path)):
            directories.append(path)

    #print("DIRECTORIES")
    #for d in directories:
        #print(d)

    return directories