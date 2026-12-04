package com.practice.multithreading;

public class MultiThreadTableDemo {
    public static void main(String args[]) {
    //   Test t = Test.instance();
    //   Test t1 = Test.instance();
    //   System.out.println(t.hashCode());
    //   System.out.println(t1.hashCode());
  //  T1 t = new T1();
    for(int i=0;i<1;i++)
    {
         T1 t = new T1();
         t.start();
    }
    
    T2 t2 = new T2();
    Thread tt = new Thread(t2);
    tt.start();
    // t.start();
    // t.start();
    }

    static class T1 extends Thread
    {
        public void run()
        {
            for(int i=1;i<=5;i++)
            {
                System.out.println(i*5);
            }
        }
    }
    static class T2 implements Runnable
    {
        public void run()
        {
             for(int i=1;i<=5;i++)
            {
                System.out.println(i*7);
            } 
        }
    }
}
