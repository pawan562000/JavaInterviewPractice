package com.practice.multithreading;

public class ThreadAndRunnableDemo
{
    public static void main(String[] args)
    {
        // for(int i=1;i<=2;i++)
        // {
        // Multithreading obj = new Multithreading();
        // obj.start();
        // }
        M2 obj2 = new M2();
        Thread t1 = new Thread(obj2);
        t1.start();
        
    }

    static class Multithreading extends Thread
    {
        public void run()
        {
              for(int i=1;i<=5;i++)
        {
            System.out.println("t1 : "+i);
        }
        }
    }
    static class M2 implements Runnable
    {
        public void run()
        {
              for(int i=1;i<=5;i++)
        {
            System.out.println("t2 : "+i);
        }
        }
    }
}
