package com.practice.exceptions;

public class ThrowAndThrowsException {
    public static void main(String args[]) {
     int age=25;
     if(age<25)
     {
         throw new ArithmeticException("not eligible");
     }
     else
     {
      System.out.println("eligible");   
     }
     A a= new A();
     a.test();
    }

    static class A
    {
        public static void test() throws ArithmeticException
        {
            int a=8;
            int b=0;
            int sum = a/b;
            System.out.println(sum);
        }
    }
}
