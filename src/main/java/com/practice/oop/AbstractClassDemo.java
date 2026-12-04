package com.practice.oop;

public class AbstractClassDemo {
    public static void main(String args[]) {
     
     B a= new B();
    //   A.test();
    //   a.test();
    a.absMethod();
    a.test();
    }

    static abstract class A
    {
        final int y;

         A(int y)
        {
            this.y=y;
            System.out.println("parameterized constructor  "+y);
        }

        A()
        {
            this(5);
            System.out.println("default constructor");

        }

        public abstract void absMethod();
       final public static void test()
        {
            System.out.println("hello");
        }
    }
    static class B extends A
    {
         public void absMethod()
         {
             System.out.println("abstract method implementation");
         }
    }
}
