package com.practice.multithreading;

import java.util.*;
public class ThreadArrayListDemo {
    public static void main(String args[]) {
        
        for(int i=1;i<=2;i++)
        {
        Test t = new Test();
        t.start();
        }     
     
    }

    static class Test extends Thread
    {
        List<Integer> list = new ArrayList<>();
        public void run()
        {
             list.add(10);
            list.add(20);
            list.add(30);
            list.add(50);
            list.remove(0);
             list.add(100);
                    System.out.println(list);

            System.out.println("hi");
        }
    }
}
