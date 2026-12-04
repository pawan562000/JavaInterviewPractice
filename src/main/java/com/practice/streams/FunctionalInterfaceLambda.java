package com.practice.streams;

public class FunctionalInterfaceLambda
{
    public static void main(String[] pawan)
    {
        A obj = (a,b)-> System.out.println(a+b);
        obj.display(10,12);
        obj.d();
        A.s();
    }

    interface A
    {
        void display(int a,int b);
        default void d()
        {
            System.out.println("----default method---");
        }
        static void s()
        {
            System.out.println("----Static method----");
        }
    }
}
