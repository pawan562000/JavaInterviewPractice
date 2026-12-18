package com.practice.oop;

public class ConstructorChainingThis {


    public static void main(String args[]) {
     
     A a= new A();
     
     // System.out.println(a.y);
      A.test();
      a.test();
    }

    static class A
    {
        int y;

         A(int y)
        {
            this.y=y;
            System.out.println("parameterized constructor"+y);
        }

        A()
        {
            this(5);
            System.out.println("default constructor");

        }
        public static void test()
        {
            System.out.println("hello");


        }
    }
}
