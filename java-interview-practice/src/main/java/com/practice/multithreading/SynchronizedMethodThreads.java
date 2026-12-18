package com.practice.multithreading;

import java.util.*;
public class SynchronizedMethodThreads {
    public static void main(String args[]) {
        

   Test obj = new Test();
   Thread1 tt= new Thread1(obj);
   tt.start();
    Thread2 tt2= new Thread2(obj);
   tt2.start();
     
    }

    static class Test
    {
        public synchronized void table(int n)
        {
            for(int i=1;i<=10;i++)
            {
                System.out.println(i*n);
            }
        }
    }
    static class Thread1 extends Thread
    {
        Test t;
        Thread1(Test t)
        {
            this.t=t;
        }
        public void run()
        {
        t.table(5);
    }
    }
    static class Thread2 extends Thread
    {
        Test t;
        Thread2(Test t)
        {
            this.t=t;
        }
        public void run()
        {
        t.table(13);
    }
    }
}
