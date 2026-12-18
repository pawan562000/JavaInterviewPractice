package com.practice.oop;

import java.util.*;
public class MethodOverridingDemo {
    public static void main(String args[]) {
      B b = new B();
      
      b.display(10);
      
    }

    interface C
    {
        public void display(int a);
    }
     static class A implements C
    {
        public void display(int a)
        {
            System.out.println("PARENT CLASS - " + a);
        }
    }
    static class B extends A
    {
        public void display(int a)
        {
            System.out.println("CHILD CLASS - " +a);
        }
    }
}
