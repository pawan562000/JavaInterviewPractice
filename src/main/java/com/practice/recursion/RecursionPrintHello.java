package com.practice.recursion;

public class RecursionPrintHello {
    public static void main(String args[]) {
        
        print();
        
    }
    static int c=0;
    public static void print()
    {
        if(c==5)
        {
            return;
        }
        c++;
        System.out.println("hello");
        print();
    }
}