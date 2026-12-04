package com.practice.recursion;

import java.util.*;
public class ReverseArrayRecursion {
    public static void main(String args[]) {
      
      int arr[]={1,2,3,4,5};
      int start=0;
      int end= arr.length-1;
      reverse(arr,0,end);
      System.out.println(Arrays.toString(arr));
    }
    
    static void reverse(int arr[],int start,int end)
    {
        while(start>end)
        {
            return;
        }
        
        int temp= arr[start];
        arr[start]=arr[end];
        arr[end]=temp;
        reverse(arr,start+1,end-1);
    }
}
 