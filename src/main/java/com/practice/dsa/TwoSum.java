package com.practice.dsa;

public class TwoSum {

    public static void main(String args[])
    {
        int arr[] = {2, 7, 11, 15};
        int target =9;
        StringBuffer sb = new StringBuffer();


        for(int i=0;i<arr.length;i++)
        {
            for(int j=i+1;j<arr.length;j++)
            {
                if(arr[i]+arr[j]==target)
                {
sb.append(i).append(" ").append(j);
                }
            }
        }
        System.out.println(sb.toString());//time complexity is O(n^2))
    }

}
