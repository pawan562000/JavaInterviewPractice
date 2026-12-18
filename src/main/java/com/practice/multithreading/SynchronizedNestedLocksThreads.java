package com.practice.multithreading;

import java.util.*;
public class SynchronizedNestedLocksThreads {
    public static void main(String args[]) {
        String r1="shubham";
        String r2="pawan";
        
        
        Thread t1 = new Thread()
        {
             public void run()
             {
         synchronized(r1)
         {
            
             System.out.println("r1 obj---------");
             synchronized(r2)
             {
                 System.out.println("r2 obj---------");
             }
         }
         }
        };
        
        Thread t2 = new Thread()
        {
              public void run()
             {
         synchronized(r1)
         {
            
             System.out.println("r2 obj---------");
             synchronized(r2)
             {
                 System.out.println("r1 obj---------");
             }
             }
         }
        };
        
        t1.start();
        t2.start();
    }
}

