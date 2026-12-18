package com.practice.dsa;

import java.util.*;
public class CustomArrayStack
{
    public static void main(String[] args)
    {
        Stack st = new Stack();
        st.push(2);
        st.push(1);
        st.push(5);
        st.push(4);
        st.push(9);
       st.printStack();
        // System.out.println(st.peak());
        List<Integer> list = new ArrayList<>();
        
        for(int i=0;i<3;i++)
        {
            list.add(st.pop());
        }
        
        System.out.println("\n"+list);
        
         for(int i=list.size()-2;i>=0;i--)
        {
            st.push(list.get(i));
        }
        st.printStack();
         //System.out.println(list);
    }

    static class Stack {

        int arr[] = new int[5];
        int top=-1;

        public boolean push(int x)
        {
            top++;
            arr[top]=x;
            return true;
        }
        public int pop()
        {
            int x = arr[top--];
            return x;
        }
        public int peak()
        {
            int x = arr[top];
            return x;
        }
        public void printStack() {

        for (int i = 0; i <= top; i++) {
          System.out.print(arr[i] + " ");
        }
      }

    }
}
